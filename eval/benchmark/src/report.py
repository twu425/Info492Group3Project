"""Build results/report.md from the latest scored run of each (mode, condition, split) (Step 8).

    python eval/benchmark/src/report.py
"""
from __future__ import annotations

import csv
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from common import CONFIG, RESULTS, RUNS

CONDITIONS = ["full", "llm_only", "rules"]
PASS = {"recall": 26, "recall_of": 36, "margin": 4, "synthetic_controls_max_fail": 1, "real_controls_max_fail": 2}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def latest_runs() -> dict[tuple[str, str, str], Path]:
    """(mode, condition, split) -> newest run dir with a summary.csv (excludes labeled dev/smoke runs)."""
    found = {}
    for d in sorted(RUNS.iterdir()) if RUNS.exists() else []:
        m = re.match(r"^(\d{4}-\d{2}-\d{2})_(detect|answer)_(full|llm_only|rules)_(synthetic|real|all)(_\d+)?$", d.name)
        if m and (d / "summary.csv").exists():
            found[(m.group(2), m.group(3), m.group(4))] = d  # sorted, so the last one wins
    return found


def read(p: Path) -> list[dict]:
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def pct(k, n):
    return f"{k}/{n} ({100 * k / n:.0f}%)" if n else "–"


def ci(k, n):
    lo, hi = wilson(k, n)
    return f"{100 * lo:.0f}–{100 * hi:.0f}%" if n else "–"


def main() -> None:
    runs = latest_runs()
    detect = {}  # condition -> rows (summary) across synthetic + real
    detect_scored = {}
    for (mode, cond, split), d in runs.items():
        if mode != "detect":
            continue
        detect.setdefault(cond, {}).update({r["rfi_id"]: r for r in read(d / "summary.csv")})
        detect_scored.setdefault(cond, []).extend(read(d / "scored.csv"))
    answer = {}
    for (mode, cond, split), d in runs.items():
        if mode == "answer":
            answer.setdefault(cond, {}).update({r["rfi_id"]: r for r in read(d / "summary.csv")})

    import json
    mc = json.loads((CONFIG / "model.json").read_text())
    L = ["# BidGrid RFI benchmark report", "",
         f"Agent model: `{mc['agent_model']}`. The live BidGrid route uses `claude-sonnet-5-5`,"
         " so these results measure BidGrid's prompt, tools and data on the benchmark model, not the production model.", ""]
    L += ["Runs used:", ""] + [f"- `{d.name}`" for d in sorted(runs.values())] + [""]
    if not runs:
        L.append("No scored runs yet.")

    def group(cond, st, ea=None, pred=lambda r: True):
        return [r for r in detect.get(cond, {}).values()
                if r["source_type"] == st and (ea is None or r["expected_action"] == ea) and pred(r)]

    def recall(cond, st="real", pred=lambda r: True):
        g = group(cond, st, "FLAG", pred)
        return sum(int(r["correct_majority"]) for r in g), len(g)

    def ctrl_fail(cond, st):
        g = group(cond, st, "NO_FLAG")
        return sum(int(r.get("control_fail") or 0) for r in g), len(g)

    def numeric(cond, st):
        s = [r for r in detect_scored.get(cond, []) if r["source_type"] == st and r["numeric_eligible"] == "1"]
        return sum(int(r["numeric_ok"] or 0) for r in s), len(s)

    # 1. headline
    L += ["## 1. Headline", "",
          "Recall = FLAG rows correct by majority vote (2 of 3 runs). Control failures = NO_FLAG rows flagged in 2 of 3 runs."
          " Numeric = flags within ±20% of the confirmed value, over all eligible runs.", "",
          "| Condition | Split | FLAG recall | 95% CI | Control failures | Numeric |",
          "|---|---|---|---|---|---|"]
    for cond in CONDITIONS:
        for st in ("real", "real_twin", "synthetic"):
            k, n = recall(cond, st)
            cf, cn = ctrl_fail(cond, st)
            nk, nn = numeric(cond, st)
            if not (n or cn):
                continue
            L.append(f"| {cond} | {st} | {pct(k, n)} | {ci(k, n)} | {pct(cf, cn)} | {pct(nk, nn)} |")
    L += ["", "Mode B (answers) was dropped for budget (2026-12-02).", ""]

    # 2. pass bar
    fk, fn = recall("full")
    lk, _ = recall("llm_only")
    rk, _ = recall("rules")
    scf, _ = ctrl_fail("full", "synthetic")
    rcf = ctrl_fail("full", "real")[0] + ctrl_fail("full", "real_twin")[0]
    have = all(detect.get(c) for c in CONDITIONS)
    items = [
        (f"Recall: Full BidGrid ≥ {PASS['recall']} of {PASS['recall_of']} real FLAG rows", f"{fk} of {fn}", fk >= PASS["recall"]),
        (f"Margin over LLM only ≥ {PASS['margin']} rows", f"{fk - lk:+d}", fk - lk >= PASS["margin"]),
        (f"Margin over Rules only ≥ {PASS['margin']} rows", f"{fk - rk:+d}", fk - rk >= PASS["margin"]),
        (f"Synthetic controls: ≤ {PASS['synthetic_controls_max_fail']} of 12 fail", f"{scf} of 12", scf <= PASS["synthetic_controls_max_fail"]),
        (f"Real controls: ≤ {PASS['real_controls_max_fail']} of 12 fail", f"{rcf} of 12", rcf <= PASS["real_controls_max_fail"]),
    ]
    L += ["## 2. Pass bar", "", "| Criterion | Result | Met? |", "|---|---|---|"]
    L += [f"| {a} | {b} | {'met' if ok else 'not met'} |" for a, b, ok in items]
    verdict = all(ok for _, _, ok in items) and have
    L += ["", f"**Pass bar {'met' if verdict else 'not met'}.**" + ("" if have else " (Not all three conditions have scored real runs yet.)"),
          "", f"The bar rests on {fn} rows. Wilson 95% intervals: Full {ci(fk, fn)}, LLM only {ci(lk, fn)}, Rules {ci(rk, fn)}."
          + (f" A {PASS['margin']}-row margin is about {100 * PASS['margin'] / fn:.0f} percentage points and is still small"
           " relative to these intervals." if fn else ""), ""]

    # Caltrans vs out of state (user requirement)
    cal = lambda r: r.get("state") == "CA"
    oth = lambda r: r.get("state") != "CA"
    n_oos = len(group("full", "real", "FLAG", oth)) or len(group("rules", "real", "FLAG", oth))
    n_all = len(group("full", "real", "FLAG")) or len(group("rules", "real", "FLAG"))
    L += ["### Caltrans vs out-of-state", "",
          f"{n_oos} of the {n_all} real FLAG rows are out of state (TxDOT, Ohio DOT, Mississippi DOT, MaineDOT), with no"
          " comparables in the DB, since bidgrid.db holds only Caltrans contracts.", "",
          "| Condition | California FLAG recall | Out-of-state FLAG recall |", "|---|---|---|"]
    for cond in CONDITIONS:
        L.append(f"| {cond} | {pct(*recall(cond, 'real', cal))} | {pct(*recall(cond, 'real', oth))} |")
    if have:
        L += ["", "Margins (Full minus baseline, rows):", ""]
        for base in ("llm_only", "rules"):
            L.append(f"- vs {base}: California {recall('full', 'real', cal)[0] - recall(base, 'real', cal)[0]:+d},"
                     f" out-of-state {recall('full', 'real', oth)[0] - recall(base, 'real', oth)[0]:+d}")
    L.append("")

    # secondary
    L += ["### Secondary results (not in the pass bar)", "", "| Condition | All 72 real rows correct | Recall, real FLAG rows with good/thin coverage |", "|---|---|---|"]
    for cond in CONDITIONS:
        g = group(cond, "real")
        k = sum(int(r["correct_majority"]) for r in g)
        L.append(f"| {cond} | {pct(k, len(g))} | {pct(*recall(cond, 'real', lambda r: r['comparable_coverage'] in ('good', 'thin')))} |")
    L.append("")

    # 3. breakdowns
    L += ["## 3. Breakdowns (real rows unless noted; accuracy = correct by majority vote, all expected actions)", ""]
    for field, st in (("fit", "real"), ("check_method", "real"), ("comparable_coverage", "real"),
                      ("agency_group", "real"), ("pin_source", "real"), ("clarity", "synthetic")):
        vals = sorted({r[field] for c in detect for r in detect[c].values() if r["source_type"] == st})
        if not vals:
            continue
        L += [f"### By {field}" + (" (synthetic only)" if st == "synthetic" else ""), "",
              "| " + field + " | " + " | ".join(CONDITIONS) + " |", "|---" * (len(CONDITIONS) + 1) + "|"]
        for v in vals:
            cells = []
            for cond in CONDITIONS:
                g = group(cond, st, None, lambda r, v=v: r[field] == v)
                cells.append(pct(sum(int(r["correct_majority"]) for r in g), len(g)) if g else "–")
            L.append(f"| {v} | " + " | ".join(cells) + " |")
        L.append("")

    # 4. run-to-run variation
    L += ["## 4. Run-to-run variation", "", "| Condition | Split | Rows split 2–1 or 1–2 | Correct runs, min–max across run 1/2/3 |", "|---|---|---|---|"]
    for cond in CONDITIONS:
        for st in ("real", "real_twin", "synthetic"):
            g = group(cond, st)
            if not g:
                continue
            per_run = Counter()
            for s in detect_scored.get(cond, []):
                if s["source_type"] == st:
                    per_run[s["run"]] += int(s["correct"])
            mm = f"{min(per_run.values())}–{max(per_run.values())} of {len(g)}" if per_run else "–"
            L.append(f"| {cond} | {st} | {sum(int(r['split']) for r in g)} of {len(g)} | {mm} |")
    L.append("")

    # 5. misses
    L += ["## 5. Real FLAG rows Full BidGrid missed", ""]
    misses = [r for r in group("full", "real", "FLAG") if r["correct_majority"] != "1"]
    if misses:
        by_rec = defaultdict(list)
        for s in detect_scored.get("full", []):
            by_rec[s["rfi_id"]].append(s)
        L += ["| Row | Agency | Coverage | Reason |", "|---|---|---|---|"]
        for r in sorted(misses, key=lambda r: r["rfi_id"]):
            reasons = Counter()
            for s in by_rec[r["rfi_id"]]:
                if s["correct"] == "1":
                    continue
                if s["parse_ok"] != "1":
                    reasons["no parseable output"] += 1
                elif int(s["n_flags"]) == 0:
                    reasons["no flag"] += 1
                elif int(s["n_on_target"]) == 0:
                    reasons["wrong item"] += 1
                else:
                    reasons["wrong flag type"] += 1
            why = reasons.most_common(1)[0][0] if reasons else "?"
            if r["comparable_coverage"] == "none" and why in ("no flag", "wrong flag type"):
                why += "; no comparables"
            L.append(f"| {r['rfi_id']} | {r['agency_group']} | {r['comparable_coverage']} | {why} |")
    else:
        L.append("None, or no Full BidGrid real run yet.")
    L.append("")

    # 6. off-target flags
    off = []
    for (mode, cond, split), d in runs.items():
        p = d / "offtarget_flags.csv"
        if mode == "detect" and split in ("real", "all") and p.exists():
            off += read(p)
    if off:
        with open(RESULTS / "offtarget_flags_real.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(off[0]))
            w.writeheader()
            w.writerows(off)
    L += ["## 6. Off-target flags on real rows", "",
          f"{len(off)} off-target flags on real FLAG/PARTIAL/INFORM rows ({dict(Counter(o['condition'] for o in off))})."
          " Not counted as false alarms; listed in `results/offtarget_flags_real.csv` for hand review.", ""]

    # observations written after the test run (hand notes)
    obs = RESULTS / "observations.md"
    if obs.exists():
        L += ["## Observations", "", obs.read_text().strip(), ""]

    # 7. bugs after freeze
    fixes = RESULTS / "post_freeze_fixes.md"
    L += ["## 7. Bugs fixed after the freeze", "", fixes.read_text().strip() if fixes.exists() else "None.", ""]

    # Sonnet spot-check (separate; not in the pass bar)
    spot = sorted(d for d in RUNS.iterdir() if d.name.endswith("sonnet_spotcheck") and (d / "summary.csv").exists()) if RUNS.exists() else []
    L += ["## Sonnet spot-check (not in the pass bar)", ""]
    if spot:
        srows = read(spot[-1] / "summary.csv")
        L += [f"Full BidGrid on `claude-sonnet-5-5` (the live product's model), 1 run each, on the 10 real FLAG rows fixed in"
              " `config/spotcheck.json`, against the Haiku majority vote on the same rows (`" + spot[-1].name + "`).", "",
              "| Row | State | Haiku (majority of 3) | Sonnet (1 run) |", "|---|---|---|---|"]
        hk = detect.get("full", {})
        for r in sorted(srows, key=lambda r: r["rfi_id"]):
            h = hk.get(r["rfi_id"], {}).get("correct_majority", "")
            L.append(f"| {r['rfi_id']} | {r.get('state', '')} | {'correct' if h == '1' else 'missed' if h == '0' else '–'} |"
                     f" {'correct' if r['correct_majority'] == '1' else 'missed'} |")
        sk = sum(int(r["correct_majority"]) for r in srows)
        hkk = sum(int(hk.get(r["rfi_id"], {}).get("correct_majority", 0) or 0) for r in srows)
        L += ["", f"Sonnet {sk} of {len(srows)}; Haiku {hkk} of {len(srows)} on the same rows. Ten rows and one Sonnet run are"
              " far too few for a model comparison; this only shows whether the Haiku result is badly off for the live model.", ""]
    else:
        L += ["Not run.", ""]

    # spend
    ledger = RESULTS / "spend.jsonl"
    L += ["## Spend", ""]
    if ledger.exists():
        import json as _j
        ent = [_j.loads(l) for l in ledger.read_text().splitlines() if l.strip()]
        L += ["| Run | Condition | Model | Jobs | Cost |", "|---|---|---|---|---|"]
        L += [f"| `{e['run']}` | {e['condition']} | {e['model']} | {e['jobs']} | ${e['cost_usd']:.3f} |" for e in ent]
        L += ["", f"Total against the $4 budget: **${sum(e['cost_usd'] for e in ent):.2f}**. Before the budget was set, two"
              " 5-row cost checks used about $0.52 (Sonnet $0.49, Haiku $0.03).", ""]
    else:
        L += ["No paid runs logged yet.", ""]

    # cost
    L += ["## Cost and time", "", "| Run | Records | Cost | Mean seconds |", "|---|---|---|---|"]
    for d in sorted(runs.values()):
        s = read(d / "scored.csv")
        cost = sum(float(r["cost_usd"] or 0) for r in s)
        ms = [float(r["ms"]) for r in s if r.get("ms")]
        L.append(f"| `{d.name}` | {len(s)} | ${cost:.2f} | {sum(ms) / len(ms) / 1000:.1f} |" if ms else f"| `{d.name}` | {len(s)} | ${cost:.2f} | – |")
    (RESULTS / "report.md").write_text("\n".join(L) + "\n")
    print(f"wrote {RESULTS / 'report.md'}")


if __name__ == "__main__":
    main()
