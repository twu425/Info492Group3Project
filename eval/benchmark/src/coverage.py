"""Comparable coverage per row from bidgrid.db alone (reporting only; never sent to the agent)."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict

from common import CONFIG, RESULTS, db_connect, load_rows, load_targets, name_matches

# DB descriptions never carry bid-sheet item numbers ("Item 12", "Ref 518", "644-6004"), so they are
# stripped from the target before matching. Codes still match through item_codes.
_PREFIX = re.compile(r"^\s*(?:items?\s+[\w.-]+|ref\s+\d+|\d{3,4}-[a-z]?\d{3,4}|\d{3}\.\d{3}|\d{6})\s*", re.I)
_PAREN_CODE = re.compile(r"\((?:code\s+)?\d{6}\)", re.I)


def db_name(target: str) -> str:
    t = _PAREN_CODE.sub("", target)
    t = _PREFIX.sub("", t)
    return t.strip() or target


ABBREV = json.loads((CONFIG / "abbreviations.json").read_text())  # frozen config
_STOP = {"item", "items", "and", "of", "the", "a", "for", "in", "with", "type", "no", "inch"}


def _stem(x: str) -> str:
    for suf in ("ing", "age", "es", "ed", "s"):
        if len(x) > len(suf) + (5 if suf == "ing" else 3) and x.endswith(suf):
            return x[: -len(suf)]
    return x


def _tokens(s: str) -> set[str]:
    from common import norm
    out = set()
    for w in norm(s).split():
        w = ABBREV.get(w, w)
        for x in w.split():
            if x not in _STOP and not x.isdigit():
                out.add(_stem(x))
    return out


def strict_match(desc: str, code: str, name: str, codes: set[str]) -> bool:
    """Every content word of the target appears in the DB description (after abbreviation expansion).
    A code match counts only if the description shares at least one content word, since Caltrans
    reuses item codes over the years (e.g. 210350 is compost in 2023 RFIs, fiber rolls in the 2026 DB)."""
    t, d = _tokens(name), _tokens(desc)
    if code in codes and t & d:
        return True
    return bool(t) and t <= d


def level(n: int, state: str) -> str:
    if state != "CA":
        return "none"
    return "good" if n >= 3 else "thin" if n >= 1 else "none"


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=["doc", "strict"], default="strict",
                    help="strict = word-subset + abbreviations (approved 2026-12-02); doc = original Step 2 fuzzy rule")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    con = db_connect()
    desc_contracts: dict[tuple[str, str], set[str]] = defaultdict(set)
    for ea, code, desc in con.execute("select contract_ea, item_code, description from line_items"):
        desc_contracts[(code or "", desc or "")].add(ea)
    keys = list(desc_contracts)

    targets = load_targets()
    RESULTS.mkdir(exist_ok=True)
    out_path = RESULTS / (args.out or "comparable_coverage.csv")
    counts = Counter()
    by_split = defaultdict(Counter)
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rfi_id", "source_type", "input_state", "comparable_coverage", "contract_count",
                    "matched_db_items", "db_match_names"])
        for row in load_rows():
            t = targets[row["rfi_id"]]
            names = [db_name(x) for x in t["target_items"]]
            codes = set(t["item_codes"])
            eas: set[str] = set()
            matched = []
            names_with_hits = {n for n in names if args.method == "strict"
                               and any(strict_match(d, c, n, codes) for c, d in keys)}
            for code, desc in keys:
                if args.method == "strict":
                    hit = any(strict_match(desc, code, n, codes) for n in names)
                    # fallback: a target with no hit at all is retried without its (parenthetical) qualifier
                    if not hit:
                        hit = any(strict_match(desc, code, re.sub(r"\(.*?\)", "", n), codes)
                                  for n in names if "(" in n and n not in names_with_hits)
                else:
                    hit = code in codes or any(name_matches(desc, n) for n in names)
                if hit:
                    eas |= desc_contracts[(code, desc)]
                    matched.append((len(desc_contracts[(code, desc)]), f"{code} {desc}"))
            matched.sort(reverse=True)
            lvl = level(len(eas), row["input_state"])
            counts[lvl] += 1
            by_split[row["source_type"]][lvl] += 1
            w.writerow([row["rfi_id"], row["source_type"], row["input_state"], lvl, len(eas),
                        " | ".join(f"{m} ({n})" for n, m in matched[:8]), " | ".join(names)])
    print(f"wrote {out_path}")
    print("all:", dict(counts))
    for st, c in by_split.items():
        print(f"{st}:", dict(c))


if __name__ == "__main__":
    main()
