"""Run one benchmark condition and write raw.jsonl (Step 4 / Step 8).

    python eval/benchmark/src/run.py --mode detect --condition full --split synthetic
    python eval/benchmark/src/run.py --mode detect --condition rules --split real
    python eval/benchmark/src/run.py --cost-check

Splits: synthetic = dev set; real = real rows + twins (+ the 22 out-of-scope rows in answer mode); all = both.
Test-set rows run only when results/frozen_config.txt exists and still matches (freeze.py --check).
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
import sys
import time

import rules
from common import (CONFIG, PROMPTS_DIR, REPO, RUNNER, RUNS, agent_input, case_id, cost_usd, exclusion_tokens, load_out_of_scope,
                    load_rows, out_of_scope_packet, parse_json_block, render_packet)
from pins import load_pins, pin_for, build_tables

PROMPTS = {"detect": PROMPTS_DIR / "detect.md", "answer": PROMPTS_DIR / "answer.md"}
LEDGER = RUNS.parent / "spend.jsonl"   # every paid run, for the budget guard
BUDGET_USD = 4.00                      # user cap (2026-12-02), counted from the ledger


def ledger_total() -> float:
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["cost_usd"] for l in LEDGER.read_text().splitlines() if l.strip())


def per_job_estimate(condition: str, model: str) -> float:
    """Mean cost per job from the ledger for this condition+model, else the cost-check figures."""
    rows = [json.loads(l) for l in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
    rows = [r for r in rows if r["condition"] == condition and r["model"] == model and r["jobs"]]
    if rows:
        return sum(r["cost_usd"] for r in rows) / sum(r["jobs"] for r in rows)
    fallback = {("full", "claude-haiku-5-5"): 0.0056, ("llm_only", "claude-haiku-5-5"): 0.0006,
                ("full", "claude-sonnet-5-5"): 0.079, ("llm_only", "claude-sonnet-5-5"): 0.018}
    return fallback.get((condition, model), 0.08)


def guard_budget(condition: str, model: str, jobs: int) -> None:
    est = per_job_estimate(condition, model) * jobs * 1.25   # 25% margin: real rows can be longer
    spent = ledger_total()
    print(f"budget: spent ${spent:.2f} of ${BUDGET_USD:.2f}; this run ~${est:.2f} ({jobs} jobs)")
    if spent + est > BUDGET_USD:
        sys.exit(f"Refusing: projected total ${spent + est:.2f} would exceed the ${BUDGET_USD:.2f} budget.")


def log_spend(name: str, condition: str, model: str, recs: list[dict]) -> None:
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"run": name, "condition": condition, "model": model, "jobs": len(recs),
                            "cost_usd": round(sum(r["cost_usd"] for r in recs), 6),
                            "at": datetime.datetime.now().isoformat(timespec="seconds")}) + "\n")


def select_cases(mode: str, split: str, ids: list[str] | None) -> list[dict]:
    """Each case: rfi_id, source_type, packet, question, pin info, exclusion tokens."""
    pins = load_pins()
    cases = []
    for r in load_rows():
        st = r["source_type"]
        if split == "synthetic" and st != "synthetic":
            continue
        if split == "real" and st == "synthetic":
            continue
        if mode == "answer" and st == "real_twin":
            continue  # twins have no real question
        cases.append({
            "rfi_id": r["rfi_id"], "source_type": st, "packet": agent_input(r),
            "question": r["question_summary"] if mode == "answer" else None,
            "pin": pins[r["rfi_id"]], "exclude": exclusion_tokens(r["rfi_id"], r["input_contract_no"]),
        })
    if mode == "answer" and split in ("real", "all"):
        districts, counties = build_tables()
        for r in load_out_of_scope():
            pin_row = {"rfi_id": r["rfi_id"], "source_type": "out_of_scope", "input_agency": r["agency"],
                       "input_contract_no": r["contract_no"], "input_project_scope": r["project_scope"],
                       "input_plan_context": "", "input_state": "CA"}
            cases.append({
                "rfi_id": r["rfi_id"], "source_type": "out_of_scope", "packet": out_of_scope_packet(r),
                "question": r["question_summary"], "pin": pin_for(pin_row, districts, counties),
                "exclude": exclusion_tokens(r["rfi_id"], r["contract_no"]),
            })
    if ids:
        cases = [c for c in cases if c["rfi_id"] in ids]
    return cases


def needs_freeze(cases: list[dict]) -> bool:
    return any(c["source_type"] != "synthetic" for c in cases)


def run_dir(mode: str, condition: str, split: str, label: str | None) -> "os.PathLike":
    base = "_".join(x for x in (datetime.date.today().isoformat(), mode, condition, split, label) if x)
    d = RUNS / base
    n = 2
    while d.exists():
        d = RUNS / f"{base}_{n}"
        n += 1
    d.mkdir(parents=True)
    return d


def run_llm(cases: list[dict], mode: str, condition: str, runs: int, concurrency: int,
            model: str | None = None) -> list[dict]:
    task = PROMPTS[mode].read_text()
    jobs, meta = [], []
    for run in range(1, runs + 1):
        for c in cases:
            cid = case_id(c["rfi_id"])
            user = render_packet(c["packet"], cid, c["question"])
            key = f"{c['rfi_id']}#{run}"
            jobs.append({"key": key, "condition": condition, "taskPrompt": task, "userMessage": user,
                         "pin": {"lat": c["pin"]["lat"], "lng": c["pin"]["lng"]}, "excludeTokens": c["exclude"],
                         **({"model": model} if model else {})})
            meta.append((c, run, cid, user))
    env = {**os.environ, "BENCH_CONCURRENCY": str(concurrency)}
    proc = subprocess.Popen(["npx", "tsx", RUNNER], cwd=REPO, env=env,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    proc.stdin.write("".join(json.dumps(j) + "\n" for j in jobs))
    proc.stdin.close()
    out = []
    for (c, run, cid, user), line in zip(meta, proc.stdout):
        res = json.loads(line)
        parsed = parse_json_block(res.get("text", "")) if res.get("ok") else None
        out.append(record(c, mode, condition, run, cid, user, res, parsed))
        print(f"  {c['rfi_id']} run {run}: {'ok' if parsed else 'NO JSON' if res.get('ok') else 'ERROR ' + res.get('error', '')[:80]}",
              flush=True)
    if proc.wait() != 0:
        sys.exit("runner failed")
    return out


def run_rules(cases: list[dict], runs: int) -> list[dict]:
    out = []
    for run in range(1, runs + 1):
        for c in cases:
            t0 = time.time()
            parsed = rules.detect({**c["packet"], "rfi_id": c["rfi_id"]})
            res = {"ok": True, "model": None, "text": json.dumps(parsed), "usage": {}, "toolCalls": [],
                   "ms": round((time.time() - t0) * 1000, 2)}
            out.append(record(c, "detect", "rules", run, c["rfi_id"], None, res, parsed))
    return out


def record(c, mode, condition, run, cid, user, res, parsed) -> dict:
    usage = res.get("usage") or {}
    return {
        "rfi_id": c["rfi_id"], "case_id": cid, "run": run, "mode": mode, "condition": condition,
        "source_type": c["source_type"],
        "input_sent": {"user_message": user, "task_prompt": PROMPTS[mode].name if condition != "rules" else None,
                       "packet": c["packet"]},
        "pin_source": c["pin"]["pin_source"], "pin_detail": c["pin"]["pin_detail"],
        "pin": {"lat": c["pin"]["lat"], "lng": c["pin"]["lng"]},
        "exclude_tokens": c["exclude"], "excluded_eas": res.get("excludedEas", []),
        "ok": res.get("ok", False), "error": res.get("error"),
        "model": res.get("model"), "temperature": res.get("temperature"),
        "raw_output": res.get("text"), "parsed": parsed, "parse_ok": parsed is not None,
        "tool_calls": res.get("toolCalls", []), "steps": res.get("steps"), "hit_cap": res.get("hitCap", False),
        "forced_final": res.get("forcedFinal", False), "finish_reason": res.get("finishReason"),
        "usage": usage, "cost_usd": cost_usd(usage, res.get("model")) if usage else 0.0, "ms": res.get("ms"),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["detect", "answer"])
    ap.add_argument("--condition", choices=["full", "llm_only", "rules"])
    ap.add_argument("--split", choices=["synthetic", "real", "all"])
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--label")
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--model", help="override the agent model (only with --label; e.g. the Sonnet spot-check)")
    ap.add_argument("--cost-check", action="store_true",
                    help="Step 7: 5 synthetic rows x 1 run, full and llm_only, then print the projected total")
    a = ap.parse_args()

    if a.cost_check:
        return cost_check(a.concurrency)
    if not (a.mode and a.condition and a.split):
        ap.error("--mode, --condition and --split are required (or --cost-check)")
    if a.condition == "rules" and a.mode != "detect":
        ap.error("rules baseline is Mode A (detect) only")
    if a.model and not a.label:
        ap.error("--model needs --label, so the run stays out of the main report")

    cases = select_cases(a.mode, a.split, a.ids)
    if a.limit:
        cases = cases[: a.limit]
    if needs_freeze(cases):
        from freeze import check
        bad = check()
        if bad:
            sys.exit(f"Refusing to run test-set rows: frozen config {'is missing' if bad == ['missing'] else 'changed: ' + ', '.join(bad)}."
                     " Run freeze.py once dev work on synthetic rows is done.")

    model = a.model or json.loads((CONFIG / "model.json").read_text())["agent_model"]
    if a.condition != "rules":
        guard_budget(a.condition, model, len(cases) * a.runs)
    d = run_dir(a.mode, a.condition, a.split, a.label)
    print(f"{len(cases)} cases x {a.runs} runs -> {d}")
    recs = run_rules(cases, a.runs) if a.condition == "rules" else run_llm(cases, a.mode, a.condition, a.runs,
                                                                             a.concurrency, a.model)
    if a.condition != "rules":
        log_spend(d.name, a.condition, model, recs)
    with open(d / "raw.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    tot = sum(r["cost_usd"] for r in recs)
    print(f"wrote {d / 'raw.jsonl'}  ({len(recs)} records, ${tot:.2f}, parse failures: {sum(not r['parse_ok'] for r in recs)})")


def cost_check(concurrency: int) -> None:
    cases = select_cases("detect", "synthetic", None)
    # 5 spread-out synthetic rows: different check methods
    pick = ["S-001", "S-007", "S-011", "S-033", "S-063"]
    cases = [c for c in cases if c["rfi_id"] in pick]
    model = json.loads((CONFIG / "model.json").read_text())["agent_model"].replace("claude-", "").replace("-", "")
    d = run_dir("costcheck", model, "", None)
    per = {}
    for cond in ("full", "llm_only"):
        recs = run_llm(cases, "detect", cond, 1, concurrency)
        with open(d / f"raw_{cond}.jsonl", "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        per[cond] = sum(r["cost_usd"] for r in recs) / len(recs)
        toks = [(r["usage"].get("inputTokens", 0), r["usage"].get("outputTokens", 0)) for r in recs]
        print(f"{cond}: ${per[cond]:.4f}/row; tokens in/out per row: {toks}; steps: {[r['steps'] for r in recs]};"
              f" hit cap: {sum(r['hit_cap'] for r in recs)}; parse ok: {sum(r['parse_ok'] for r in recs)}/{len(recs)}")
    a_rows, b_rows, runs = 147, 160, 3
    proj_a = a_rows * runs * (per["full"] + per["llm_only"])
    proj_b = b_rows * runs * (per["full"] + per["llm_only"])  # answer prompts assumed similar size to detect
    judge_calls = 138 * runs * 2
    pr = json.loads((CONFIG / "pricing.json").read_text())["usd_per_mtok"][
        json.loads((CONFIG / "model.json").read_text())["judge_model"]]
    proj_j = judge_calls * (1500 * pr["input"] + 150 * pr["output"]) / 1e6  # ~1.5k in / 150 out tokens per call
    print(f"\nProjected: Mode A ${proj_a:.0f}  Mode B ${proj_b:.0f}  judge ({judge_calls} calls) ~${proj_j:.0f}"
          f"  total ~${proj_a + proj_b + proj_j:.0f}")
    print("(Mode B projected from Mode A per-row costs; dev iterations on synthetic rows are extra.)")


if __name__ == "__main__":
    main()
