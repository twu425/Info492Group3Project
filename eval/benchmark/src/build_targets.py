"""Build target_items.csv from bid_items (Step 2 rules). Prints rows that need review."""
from __future__ import annotations

import csv
import json
import re

from common import PAIRS, TARGETS_CSV, load_rows, parse_schedule

DROP = [r"^sheet\b", r"^drawing\b", r"^working days$", r"^bid item list$", r"^engineer'?s estimate$", r"^ramp closure$"]
STRIP = ["(no pay items)", "(no pay item)", "(no item)", "(two lines)",
         "(not in contract)"]  # last one is an addition to the doc's list
SIX = re.compile(r"^\d{6}$")
EMBEDDED_CODE = re.compile(r"\((?:code\s+)?(\d{6})\)")  # e.g. "(code 210350)", "(560218)" — addition
ITEM_NO = re.compile(r"^item\s+(\d+)\b", re.I)
RANGE = re.compile(r"^(?:(?P<pre>.*?)\s*)?items\s+(?P<a>\d+)\s*-\s*(?P<b>\d+)\b\s*(?P<post>.*)$", re.I)


def schedule_item_no(name: str) -> int | None:
    m = ITEM_NO.match(name)
    return int(m.group(1)) if m else None


def build(row: dict) -> tuple[list[str], list[str], list[str]]:
    """Returns (targets, codes, review_notes)."""
    sched = parse_schedule(row["input_schedule_items"])
    targets, codes, notes = [], [], []
    for raw in row["bid_items"].split(";"):
        part = raw.strip()
        if not part:
            continue
        if any(re.search(p, part, re.I) for p in DROP):
            continue
        for s in STRIP:
            if s in part.lower():
                if s == "(not in contract)":
                    notes.append("stripped '(not in contract)' (not in doc's strip list)")
                part = re.sub(re.escape(s), "", part, flags=re.I).strip()
        if SIX.match(part):
            codes.append(part)
            continue
        for c in EMBEDDED_CODE.findall(part):
            codes.append(c)
            notes.append(f"embedded code {c} also added to item_codes")
        # ranges / "All items": expand to the matching schedule lines (not covered by the doc's rules)
        if part.lower() == "all items":
            targets += [s["item"] for s in sched]
            notes.append("'All items' expanded to every schedule line")
            continue
        m = RANGE.match(part)
        if m:
            a, b = int(m.group("a")), int(m.group("b"))
            hit = [s["item"] for s in sched if (n := schedule_item_no(s["item"])) is not None and a <= n <= b]
            if hit:
                targets += list(dict.fromkeys(hit))
                notes.append(f"range items {a}-{b} expanded to {len(set(hit))} schedule lines")
                continue
            notes.append(f"range items {a}-{b} matched no numbered schedule line; kept as text")
        targets.append(part)
    if not targets:
        if sched:
            # User decision 2026-12-02: when no item is named, every schedule line is a target
            # (R-012 whole-estimate question; R-024 lead time covers fence and gates).
            targets = [s["item"] for s in sched]
            notes.append(f"rule 5: no item left; all {len(sched)} schedule line(s) used")
        else:
            notes.append("rule 5: no item left and schedule empty")
    return list(dict.fromkeys(targets)), list(dict.fromkeys(codes)), notes


def main() -> None:
    rows = load_rows()
    by_id = {r["rfi_id"]: r for r in rows}
    built = {r["rfi_id"]: build(r) for r in rows}

    # rule 8: twins copy their parent's targets
    for r in rows:
        if r["source_type"] == "real_twin":
            m = re.search(r"Twin of (R-\d{3})", r["notes"])
            if not m:
                raise SystemExit(f"{r['rfi_id']}: can't find parent in notes {r['notes']!r}")
            t, c, _ = built[m.group(1)]
            built[r["rfi_id"]] = (t, c, [f"copied from parent {m.group(1)}"])

    partner = {}
    for a, b in PAIRS:
        partner[a], partner[b] = b, a

    with open(TARGETS_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rfi_id", "target_items", "item_codes", "partner_items", "review_note"])
        for r in rows:
            rid = r["rfi_id"]
            t, c, notes = built[rid]
            p = built[partner[rid]][0] if rid in partner else []
            w.writerow([rid, json.dumps(t), json.dumps(c), json.dumps(p), "; ".join(notes)])

    print(f"wrote {TARGETS_CSV} ({len(rows)} rows)")
    for r in rows:
        t, c, notes = built[r["rfi_id"]]
        if notes and not notes[0].startswith("copied"):
            print(f"  REVIEW {r['rfi_id']}: bid_items={r['bid_items']!r} -> targets={t} codes={c} | {'; '.join(notes)}")


if __name__ == "__main__":
    main()
