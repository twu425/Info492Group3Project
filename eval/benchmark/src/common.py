"""Shared helpers for the BidGrid RFI benchmark: loading rows, building agent input, matching items."""
from __future__ import annotations

import csv
import json
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent          # eval/benchmark/src
BENCH = HERE.parent                              # eval/benchmark
REPO = BENCH.parent.parent
DATA = BENCH / "data"                            # source CSVs (never edited)
CONFIG = BENCH / "config"                        # frozen inputs
PROMPTS_DIR = BENCH / "prompts"
RESULTS = BENCH / "results"                      # coverage, report, frozen config
RUNS = RESULTS / "runs"                          # one folder per run
RUNNER = "eval/benchmark/src/runner.ts"          # relative to REPO
BENCH_CSV = DATA / "bidgrid_rfi_benchmark_with_inputs.csv"
PRICING_CSV = DATA / "construction_pricing_rfis.csv"
TARGETS_CSV = CONFIG / "target_items.csv"
DB_PATH = REPO / "scraper" / "data" / "bidgrid.db"

MATCH_THRESHOLD = 80  # rapidfuzz token_set_ratio; tune on synthetic rows only, then freeze.

PAIRS = [("R-005", "R-006"), ("R-038", "R-039"), ("R-031", "R-032")]
EXTRA_EXCLUSIONS = {"R-019": ["10A2301", "10A2302", "10A2303"]}

OUT_OF_SCOPE_IDS = [f"RFI-{n:03d}" for n in
                    [1, 2, 5, 6, 7, 9, 10, 18, 22, 23, 26, 27, 28, 29, 30, 32, 33, 35, 36, 37, 38, 40]]


def load_rows() -> list[dict]:
    with open(BENCH_CSV, newline="") as f:
        return list(csv.DictReader(f))


def rows_by_id() -> dict[str, dict]:
    return {r["rfi_id"]: r for r in load_rows()}


def split_of(row: dict) -> str:
    return "synthetic" if row["source_type"] == "synthetic" else "real"  # twins are test set


def parse_schedule(text: str) -> list[dict]:
    text = (text or "").strip()
    if not text or text == "(none listed)":
        return []
    out = []
    for line in text.split("; "):
        parts = [p.strip() for p in line.split(" | ")]
        if len(parts) != 3:
            raise ValueError(f"bad schedule line: {line!r}")
        item, unit, qty = ("" if p == "-" else p for p in parts)
        out.append({"item": item, "unit": unit, "quantity": qty})
    return out


_SYN_AGENCY = re.compile(r"^Synthetic \((.+)-style\)$")


def mask_synthetic(agency: str, contract_no: str) -> tuple[str, str]:
    """Hide the synthetic marker from the agent (user decision 2026-12-02)."""
    m = _SYN_AGENCY.match(agency or "")
    if m:
        agency = m.group(1)
    if re.fullmatch(r"SYN-\d+", contract_no or ""):
        contract_no = ""
    return agency, contract_no


def agent_input(row: dict) -> dict:
    """The only fields the agent sees in Mode A (plus question_summary in Mode B, added by caller)."""
    agency, contract_no = mask_synthetic(row["input_agency"], row["input_contract_no"])
    return {
        "rfi_id": row["rfi_id"],
        "agency": agency,
        "state": row["input_state"],
        "contract_no": contract_no,
        "project_scope": row["input_project_scope"],
        "working_days": row["input_working_days"],
        "schedule_items": parse_schedule(row["input_schedule_items"]),
        "plan_context": row["input_plan_context"],
    }


def norm(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def fuzzy(a: str, b: str) -> float:
    from rapidfuzz import fuzz
    return fuzz.token_set_ratio(norm(a), norm(b))


def load_targets() -> dict[str, dict]:
    out = {}
    with open(TARGETS_CSV, newline="") as f:
        for r in csv.DictReader(f):
            out[r["rfi_id"]] = {k: json.loads(r[k]) for k in ("target_items", "item_codes", "partner_items")}
    return out


_ID_PATTERNS = [
    re.compile(r"\b(?:items?|ref)\s+(?:no\.?\s*)?([0-9]+(?:[.-][0-9a-z]+)?)", re.I),  # Item 12, Ref 452, Item 650-6205
    re.compile(r"\b(\d{3,4}-[a-z]?\d{3,4})\b", re.I),  # 644-6004, 221-A001, 3077-6065
    re.compile(r"\b(\d{3}\.\d{3})\b"),                   # 206.092
    re.compile(r"\b(\d{6})\b"),                          # Caltrans 6-digit item code
]


def item_ids(text: str) -> set[str]:
    """Item numbers / codes in a name, normalized (leading zeros dropped, lowercase)."""
    ids = set()
    for p in _ID_PATTERNS:
        for m in p.findall(text or ""):
            ids.add(m.lower().lstrip("0") or "0")
    return ids


def name_matches(text: str, name: str, threshold: int = MATCH_THRESHOLD) -> bool:
    """Fuzzy match, but when both sides carry item numbers/codes they must share one
    (user decision 2026-12-02: stops 'Item 8 Fence' matching 'Item 9 Fence', 644-6001 vs 644-6004)."""
    a, b = item_ids(text), item_ids(name)
    if a and b and not (a & b):
        return False
    return fuzzy(text, name) >= threshold


def matches_any(text: str, names: list[str], codes: list[str] = (), threshold: int = MATCH_THRESHOLD) -> bool:
    if any(c and c in (text or "") for c in codes):
        return True
    return any(name_matches(text, n, threshold) for n in names)


def db_connect() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


# ---------- run-time helpers ----------

def case_id(rfi_id: str) -> str:
    """Opaque id sent to the agent: R-/S-/T- prefixes would reveal real/synthetic/twin (twins are always NO_FLAG)."""
    import hashlib
    return "case-" + hashlib.sha256(f"bidgrid-rfi:{rfi_id}".encode()).hexdigest()[:8]


def exclusion_tokens(rfi_id: str, contract_no: str) -> list[str]:
    toks = [t for t in re.findall(r"[A-Za-z0-9-]+", contract_no or "") if len(t.replace("-", "")) >= 5]
    return toks + EXTRA_EXCLUSIONS.get(rfi_id, [])


def load_out_of_scope() -> list[dict]:
    with open(PRICING_CSV, newline="") as f:
        rows = {r["rfi_id"]: r for r in csv.DictReader(f)}
    return [rows[i] for i in OUT_OF_SCOPE_IDS]


def render_packet(p: dict, cid: str, question: str | None = None) -> str:
    lines = [
        "Pre-bid question review" if question else "Pre-bid bid schedule review",
        f"Case id: {cid}",
        f"Agency: {p.get('agency') or '(not given)'}",
        f"State: {p.get('state') or '(not given)'}",
        f"Contract: {p.get('contract_no') or '(not given)'}",
        f"Project scope: {p.get('project_scope') or '(not given)'}",
        f"Working days: {p.get('working_days') or '(not given)'}",
        "",
        "Bid schedule (item | unit | quantity; blank means not given):",
    ]
    if p.get("schedule_items"):
        for i, s in enumerate(p["schedule_items"], 1):
            lines.append(f"{i}. {s['item'] or '(blank)'} | {s['unit'] or '(blank)'} | {s['quantity'] or '(blank)'}")
    elif p.get("schedule_text"):
        lines.append(p["schedule_text"])
    else:
        lines.append("(no lines listed)")
    lines += ["", "Facts from the plans and specs:", p.get("plan_context") or "(none given)"]
    if question:
        lines += ["", "Bidder's question:", question]
    lines += ["", f'Use "{cid}" as rfi_id in your JSON.']
    return "\n".join(lines)


def out_of_scope_packet(r: dict) -> dict:
    return {
        "rfi_id": r["rfi_id"], "agency": r["agency"], "state": "CA",
        "contract_no": r["contract_no"], "project_scope": r["project_scope"], "working_days": "",
        "schedule_items": [],
        "schedule_text": f"Bid items: {r['bid_items'] or '(not given)'}\nQuantities or amounts: {r['quantities_or_amounts'] or '(not given)'}",
        "plan_context": f"District: {r['district']}" if r.get("district") else "",
    }


def parse_json_block(text: str) -> dict | None:
    """Last JSON object in the text (fenced or bare)."""
    if not text:
        return None
    fences = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    for cand in reversed(fences):
        try:
            return json.loads(cand)
        except json.JSONDecodeError:
            pass
    # scan for balanced {...} from each '{', keep the last that parses
    best = None
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        depth = 0
        in_str = esc = False
        for j in range(i, len(text)):
            c = text[j]
            if in_str:
                esc = (c == "\\") and not esc
                if c == '"' and not esc:
                    in_str = False
                continue
            if c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    try:
                        best = json.loads(text[i:j + 1])
                    except json.JSONDecodeError:
                        pass
                    break
    return best


def cost_usd(usage: dict, model: str | None = None) -> float:
    table = json.loads((CONFIG / "pricing.json").read_text())["usd_per_mtok"]
    model = model or json.loads((CONFIG / "model.json").read_text())["agent_model"]
    pr = table[model]
    cr, cw = usage.get("cacheReadTokens", 0), usage.get("cacheWriteTokens", 0)
    plain = max(0, usage.get("inputTokens", 0) - cr - cw)
    return round((plain * pr["input"] + cr * pr["cache_read"] + cw * pr["cache_write"]
                  + usage.get("outputTokens", 0) * pr["output"]) / 1e6, 6)
