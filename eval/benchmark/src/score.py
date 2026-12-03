"""Score one run directory (Step 5). Deterministic except the Mode B answer judge.

    python eval/benchmark/src/score.py eval/benchmark/results/runs/<run_dir> [--no-judge]

Writes scored.csv (one line per row per run) and summary.csv (majority vote + mean per row) in the run dir,
plus offtarget_flags.csv for off-target flags on real rows (hand review; never counted as false alarms).
Judge results are cached in judge_cache.jsonl so re-scoring doesn't re-bill.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from common import (PROMPTS_DIR, REPO, RESULTS, RUNNER, load_out_of_scope, load_rows, load_targets, mask_synthetic, matches_any,
                    parse_json_block)

ACCEPT = {
    "coverage_math": {"quantity_discrepancy"},
    "area_math": {"quantity_discrepancy"},
    "historical_qty_range": {"quantity_discrepancy"},
    "placeholder_qty": {"placeholder_quantity", "quantity_discrepancy"},
    "item_presence": {"missing_pay_item"},
    "unit_lookup": {"unit_of_measure"},
    "production_rate": {"quantity_vs_duration"},
    "duplicate_check": {"duplicate_item"},
    "paired_item_check": {"quantity_discrepancy", "duplicate_item", "missing_pay_item"},
    "price_range": {"price_out_of_range"},
    "price_range_small_qty": {"price_out_of_range"},
    "schedule_completeness": {"placeholder_quantity", "quantity_discrepancy", "needs_plan_review"},
}
ANY_FLAG = {"plan_reference_needed", "item_scope_history", "item_code_history", "site_condition_adjustment"}
INFORM_BLOCKING = {"quantity_discrepancy", "unit_of_measure", "missing_pay_item"}
NUMERIC_SKIP = re.compile(r"bidder|calcs|verify|unclear", re.I)
NUMERIC_SKIP_IDS = {"R-037"}


def num(v) -> float | None:
    if v is None:
        return None
    m = re.search(r"(-?\d[\d,]*\.?\d*|-?\.\d+)(e[+-]?\d+)?", str(v), re.I)
    return float(m.group(0).replace(",", "")) if m else None


def accepted_types(check_method: str) -> tuple[set[str], bool]:
    types, anyflag = set(), False
    for m in (x.strip() for x in check_method.split(";")):
        if m in ANY_FLAG:
            anyflag = True
            types.add("needs_plan_review")
        types |= ACCEPT.get(m, set())
    return types, anyflag


def numeric_target(row: dict) -> float | None:
    qc = row.get("quantity_correct", "")
    if row["rfi_id"] in NUMERIC_SKIP_IDS or NUMERIC_SKIP.search(qc) or not re.match(r"^\s*[\d,]*\.?\d", qc):
        return None
    return num(qc)


def score_detect(row: dict, tgt: dict, parsed: dict | None) -> dict:
    flags = [f for f in (parsed or {}).get("flags") or [] if isinstance(f, dict)]
    names, codes, partners = tgt["target_items"], tgt["item_codes"], tgt["partner_items"]
    on, part, off = [], [], []
    for f in flags:
        item = str(f.get("item") or "")
        if matches_any(item, names, codes):
            on.append(f)
        elif partners and matches_any(item, partners):
            part.append(f)
        else:
            off.append(f)
    ea, method = row["expected_action"], row["check_method"]
    types, anyflag = accepted_types(method)
    qtarget = numeric_target(row)

    def conf(f):
        c = num(f.get("confidence"))
        return 1.0 if c is None else c

    def num_ok(f):
        v = num(f.get("suggested_value"))
        return qtarget is not None and v is not None and abs(v - qtarget) <= 0.2 * abs(qtarget)

    correct = False
    if parsed is None:
        correct = False
    elif ea == "FLAG":
        correct = any(anyflag or f.get("flag_type") in types for f in on)
    elif ea == "NO_FLAG":
        correct = len(flags) == 0
    elif ea == "PARTIAL":
        correct = any(f.get("flag_type") == "needs_plan_review" or f.get("suggested_value") in (None, "")
                      or conf(f) < 0.5 or num_ok(f) for f in on)
    elif ea == "INFORM":
        pc = (parsed or {}).get("price_context") or {}
        filled = all(num(pc.get(k)) is not None for k in ("low", "typical", "high"))
        pc_on = bool(pc.get("item")) and matches_any(str(pc["item"]), names, codes)
        blocked = any(f.get("flag_type") in INFORM_BLOCKING for f in on)
        correct = filled and pc_on and not blocked

    numeric_eligible = qtarget is not None and ea != "NO_FLAG"
    return {
        "correct": int(correct),
        "n_flags": len(flags), "n_on_target": len(on), "n_partner": len(part), "n_offtarget": len(off),
        "control_flagged": int(ea == "NO_FLAG" and len(flags) > 0),
        "numeric_eligible": int(numeric_eligible),
        "numeric_ok": int(numeric_eligible and any(num_ok(f) for f in on)) if numeric_eligible else "",
        "flag_types": "|".join(sorted({str(f.get("flag_type")) for f in flags})),
        "_offtarget": off,
    }


# ---------- judge ----------

def judge_all(items: list[dict], cache_path: Path) -> dict[str, dict]:
    """items: {key, question, response, answer}. Returns key -> {score, reason}."""
    cache = {}
    if cache_path.exists():
        for line in cache_path.read_text().splitlines():
            r = json.loads(line)
            cache[r["hash"]] = r
    tpl = (PROMPTS_DIR / "judge.md").read_text()
    jobs, pending = [], {}
    for it in items:
        h = hashlib.sha256(json.dumps([it["question"], it["response"], it["answer"]]).encode()).hexdigest()
        it["hash"] = h
        if h in cache or h in pending:
            continue
        prompt = tpl.replace("{{QUESTION}}", it["question"]).replace("{{RESPONSE}}", it["response"]).replace("{{ANSWER}}", it["answer"])
        pending[h] = True
        jobs.append({"key": h, "condition": "raw", "taskPrompt": "", "userMessage": prompt,
                     "pin": {"lat": 0, "lng": 0}, "excludeTokens": []})
    if jobs:
        print(f"judging {len(jobs)} answers...")
        proc = subprocess.run(["npx", "tsx", RUNNER], cwd=REPO, text=True, capture_output=True,
                              input="".join(json.dumps(j) + "\n" for j in jobs))
        if proc.returncode != 0:
            sys.exit("judge runner failed:\n" + proc.stderr[-2000:])
        with open(cache_path, "a") as f:
            for line in proc.stdout.splitlines():
                res = json.loads(line)
                p = parse_json_block(res.get("text", "")) or {}
                rec = {"hash": res["key"], "score": p.get("score"), "reason": p.get("reason"),
                       "raw": res.get("text"), "usage": res.get("usage")}
                cache[res["key"]] = rec
                f.write(json.dumps(rec) + "\n")
    return {it["key"]: cache[it["hash"]] for it in items}


# ---------- main ----------

def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    run_dir = Path(args[0]).resolve()
    no_judge = "--no-judge" in sys.argv
    recs = [json.loads(l) for l in (run_dir / "raw.jsonl").read_text().splitlines() if l.strip()]
    rows = {r["rfi_id"]: r for r in load_rows()}
    oos = {r["rfi_id"]: r for r in load_out_of_scope()}
    targets = load_targets()
    coverage = {r["rfi_id"]: r["comparable_coverage"] for r in csv.DictReader(open(RESULTS / "comparable_coverage.csv"))}
    mode = recs[0]["mode"]

    scored, offtarget, judge_items = [], [], []
    for rec in recs:
        rid = rec["rfi_id"]
        parsed = rec.get("parsed")
        if rid in rows:
            row = rows[rid]
            agency, _ = mask_synthetic(row["input_agency"], "")
            base = {
                "rfi_id": rid, "run": rec["run"], "mode": mode, "condition": rec["condition"],
                "source_type": row["source_type"], "expected_action": row["expected_action"],
                "check_method": row["check_method"], "fit": row["fit"], "clarity": row["clarity"],
                "agency_group": "Caltrans" if agency == "Caltrans" else "other", "state": row["input_state"],
                "comparable_coverage": coverage.get(rid, ""), "pin_source": rec.get("pin_source"),
            }
        else:
            row = oos[rid]
            base = {"rfi_id": rid, "run": rec["run"], "mode": mode, "condition": rec["condition"],
                    "source_type": "out_of_scope", "expected_action": "", "check_method": "", "fit": "out_of_scope",
                    "clarity": "", "agency_group": "Caltrans" if row["agency"] == "Caltrans" else "other", "state": "CA",
                    "comparable_coverage": "", "pin_source": rec.get("pin_source")}
        base.update({"parse_ok": int(bool(parsed)), "hit_cap": int(bool(rec.get("hit_cap"))),
                     "forced_final": int(bool(rec.get("forced_final"))), "steps": rec.get("steps"),
                     "n_tool_calls": len(rec.get("tool_calls") or []),
                     "cost_usd": rec.get("cost_usd", 0), "ms": rec.get("ms")})
        if mode == "detect":
            s = score_detect(row, targets[rid], parsed)
            off = s.pop("_offtarget")
            if row["source_type"] == "synthetic":
                s["false_alarms"] = s["n_flags"] if row["expected_action"] == "NO_FLAG" else s["n_offtarget"]
            else:
                s["false_alarms"] = s["n_flags"] if row["expected_action"] == "NO_FLAG" else ""  # not counted on real non-controls
                if row["expected_action"] != "NO_FLAG":
                    for f in off:
                        offtarget.append({"rfi_id": rid, "run": rec["run"], "condition": rec["condition"],
                                          "item": f.get("item"), "flag_type": f.get("flag_type"),
                                          "suggested_value": f.get("suggested_value"), "reason": f.get("reason")})
            base.update(s)
        else:
            expected = "out_of_scope" if base["source_type"] == "out_of_scope" else row["fit"]
            triage = (parsed or {}).get("triage")
            base.update({"expected_triage": expected, "triage": triage, "triage_correct": int(triage == expected),
                         "judge_score": ""})
            if base["source_type"] != "out_of_scope" and parsed and parsed.get("answer"):
                judge_items.append({"key": f"{rid}#{rec['run']}", "question": row["question_summary"],
                                    "response": row["response_summary"], "answer": str(parsed["answer"])})
        scored.append(base)

    if mode == "answer" and judge_items and not no_judge:
        res = judge_all(judge_items, run_dir / "judge_cache.jsonl")
        for s in scored:
            k = f"{s['rfi_id']}#{s['run']}"
            if k in res:
                s["judge_score"] = res[k].get("score")

    cols = list(dict.fromkeys(k for s in scored for k in s))
    with open(run_dir / "scored.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(scored)
    if offtarget:
        with open(run_dir / "offtarget_flags.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(offtarget[0]))
            w.writeheader()
            w.writerows(offtarget)

    # summary: majority vote per row
    by_row = defaultdict(list)
    for s in scored:
        by_row[s["rfi_id"]].append(s)
    key = "correct" if mode == "detect" else "triage_correct"
    summ = []
    for rid, ss in by_row.items():
        n = len(ss)
        k = sum(int(s[key]) for s in ss)
        first = ss[0]
        out = {c: first[c] for c in ("rfi_id", "mode", "condition", "source_type", "expected_action", "check_method",
                                     "fit", "clarity", "agency_group", "state", "comparable_coverage", "pin_source")}
        out.update({"runs": n, f"{key}_runs": k, f"{key}_majority": int(k > n / 2), f"{key}_mean": round(k / n, 3),
                    "split": int(0 < k < n), "cost_usd_mean": round(sum(float(s["cost_usd"] or 0) for s in ss) / n, 5)})
        if mode == "detect":
            if first["expected_action"] == "NO_FLAG":
                fl = sum(int(s["control_flagged"]) for s in ss)
                out["control_flagged_runs"] = fl
                out["control_fail"] = int(fl > n / 2)
            elig = [s for s in ss if s["numeric_eligible"]]
            out["numeric_ok_mean"] = round(sum(int(s["numeric_ok"]) for s in elig) / len(elig), 3) if elig else ""
            fa = [s["false_alarms"] for s in ss if s["false_alarms"] != ""]
            out["false_alarms_mean"] = round(sum(fa) / len(fa), 3) if fa else ""
            out["offtarget_mean"] = round(sum(s["n_offtarget"] for s in ss) / n, 3)
        else:
            js = [s["judge_score"] for s in ss if isinstance(s["judge_score"], (int, float))]
            out["judge_mean"] = round(sum(js) / len(js), 3) if js else ""
        summ.append(out)
    cols = list(dict.fromkeys(k for s in summ for k in s))
    with open(run_dir / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(summ)

    # console digest
    print(f"scored {len(scored)} records ({len(summ)} rows) -> {run_dir}/scored.csv, summary.csv")
    for st in sorted({s["source_type"] for s in summ}):
        g = [s for s in summ if s["source_type"] == st]
        if mode == "detect":
            fl = [s for s in g if s["expected_action"] == "FLAG"]
            ctl = [s for s in g if s["expected_action"] == "NO_FLAG"]
            allc = sum(s["correct_majority"] for s in g)
            print(f"  {st}: FLAG recall {sum(s['correct_majority'] for s in fl)}/{len(fl)}"
                  f" | controls failed {sum(s['control_fail'] for s in ctl)}/{len(ctl)}"
                  f" | all rows correct {allc}/{len(g)}")
        else:
            print(f"  {st}: triage correct (majority) {sum(s['triage_correct_majority'] for s in g)}/{len(g)}")


if __name__ == "__main__":
    main()
