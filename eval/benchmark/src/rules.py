"""Rules-only baseline (Step 4): deterministic, no LLM, no historical data. Mode A only.

Exactly the six checks the doc lists:
 1. area/coverage math from numbers in input_plan_context (flag quantity_discrepancy when >25% off)
 2. fixed unit table for common item names (unit_of_measure)
 3. placeholder: quantity 1 on an LF, SQFT, SY or CY item (placeholder_quantity)
 4. duplicates: two lines whose names match after stripping item numbers (duplicate_item)
 5. time items: TRO in WDAY != working days; barricades in MO < ceil(working days / 22) (quantity_vs_duration)
 6. missing quantity: an empty quantity on a non-LS line (needs_plan_review)

Built and tuned on synthetic rows only; frozen with the rest of the config.
"""
from __future__ import annotations

import math
import re

TOLERANCE = 0.25
DENSITY_LB_CF = 145  # compacted HMA / base, same default as BidGrid's computeQuantity

# (pattern on lowercased item name, allowed units). First match wins, so specific patterns come first.
UNIT_TABLE: list[tuple[str, set[str]]] = [
    (r"\bmobilization\b", {"LS"}),
    (r"clearing and grubbing", {"LS"}),
    (r"street sweeping", {"LS"}),
    (r"traffic control system", {"LS"}),
    (r"time.related overhead|\btro\b", {"WDAY", "LS"}),
    (r"barricades", {"MO"}),
    (r"field office", {"MO"}),
    (r"hydraulic mulch|hydroseed", {"SQFT", "SF", "SQYD", "SY", "ACR"}),
    (r"riprap|\brsp\b|rock slope protection", {"CY", "TON"}),
    (r"compost", {"CY"}),
    (r"wood mulch", {"CY"}),
    (r"end section", {"EA"}),
    (r"pull box", {"EA"}),
    (r"sign assembly|roadside sign", {"EA"}),
    (r"fiber roll", {"LF"}),
    (r"\bfence\b", {"LF"}),
    (r"guardrail", {"LF"}),
    (r"stripe|striping|center ?line|edge line", {"LF", "MILE"}),
    (r"conduit|\bpipe\b|culvert|\brcp\b", {"LF"}),
    (r"tack coat|prime coat", {"GAL", "TON"}),
    (r"\bhma\b|hot mix asphalt|superpave", {"TON"}),
    (r"aggregate base", {"CY", "TON"}),
    (r"excavation|embankment|borrow", {"CY"}),
    (r"remove concrete|remove .*pavement|pavement removal", {"SY", "SQYD", "CY", "SQFT", "SF"}),
    (r"structural concrete|concrete,? minor structures|abutment concrete|footing concrete", {"CY"}),
]

UNIT_ALIASES = {"SQYD": "SY", "SF": "SQFT"}
PLACEHOLDER_UNITS = {"LF", "SQFT", "SY", "CY"}

_NUM = r"(\d[\d,]*(?:\.\d+)?|\.\d+)"
_TOKEN = re.compile(
    _NUM + r"\s*-?\s*(gal\s*/\s*s(?:y|qyd)|square feet|sq\.? ?ft|sf|square yards|sy|sqyd|acres?|"
    r"cubic yards|cy|tons?|lf|linear feet|miles?|mi\b|inch(?:es)?|in\.|ft|feet|foot)\b",
    re.I,
)
_DIM = re.compile(_NUM + r"\s*(?:ft|feet)?\s*[x×]\s*" + _NUM + r"\s*(?:ft|feet)\b", re.I)


def unit_of(u: str) -> str:
    u = (u or "").upper().strip()
    return UNIT_ALIASES.get(u, u)


def num(s: str) -> float | None:
    try:
        return float(str(s).replace(",", ""))
    except (TypeError, ValueError):
        return None


def strip_item_no(name: str) -> str:
    n = re.sub(r"^\s*(item|ref)\s+[\w.-]+\s*", "", name or "", flags=re.I)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", n.lower())).strip()


_LIST = re.compile(r"((?:" + _NUM + r"\s*,\s*)+" + _NUM + r",?\s+and\s+" + _NUM + r")\s*(miles?|tons?|cy|sf|sy|lf|ft|feet)\b", re.I)


def expand_lists(text: str) -> str:
    """'4.1, 5.6 and 6.7 miles' -> '4.1 miles, 5.6 miles and 6.7 miles'."""
    def rep(m):
        unit = m.group(m.lastindex)
        nums = re.findall(_NUM, m.group(1))
        return ", ".join(f"{n} {unit}" for n in nums[:-1]) + f" and {nums[-1]} {unit}"
    return _LIST.sub(rep, text)


def clause_at(text: str, start: int, end: int) -> str:
    """The clause around a match: bounded by '. ', ', ', ';' (commas inside numbers don't split)."""
    left = max(text.rfind(". ", 0, start), text.rfind(", ", 0, start), text.rfind(";", 0, start))
    rights = [i for i in (text.find(". ", end), text.find(", ", end), text.find(";", end)) if i != -1]
    return text[left + 1: min(rights) if rights else len(text)]


def extract(text: str) -> dict[str, list[float]]:
    """Pull measured values from plan context text, in base units (ft, sf, sy, acres, cy, ton, gal/sy, miles)."""
    text = expand_lists(text)
    out = {k: [] for k in ("area_sf", "area_sy", "acres", "len_ft", "depth_ft", "cy", "ton", "rate_gal_sy", "miles")}
    for a, b in _DIM.findall(text):
        out["area_sf"].append(num(a) * num(b))
    for m in _TOKEN.finditer(text):
        v, u = num(m.group(1)), m.group(2).lower().replace(" ", "")
        if v is None:
            continue
        ctx = clause_at(text, m.start(), m.end()).lower()
        is_depth = any(k in ctx for k in ("deep", "depth", "thick", "layer"))
        if u.startswith("gal"):
            out["rate_gal_sy"].append(v)
        elif u in ("squarefeet", "sqft", "sq.ft", "sf"):
            out["area_sf"].append(v)
        elif u in ("squareyards", "sy", "sqyd"):
            out["area_sy"].append(v)
        elif u.startswith("acre"):
            out["acres"].append(v)
        elif u in ("cubicyards", "cy"):
            out["cy"].append(v)
        elif u.startswith("ton"):
            out["ton"].append(v)
        elif u.startswith("mile") or u == "mi":
            out["miles"].append(v)
            out["len_ft"].append(v * 5280)
        elif u.startswith("inch") or u == "in.":
            if is_depth:
                out["depth_ft"].append(v / 12)
        elif u in ("ft", "feet", "foot", "lf", "linearfeet"):
            (out["depth_ft"] if is_depth else out["len_ft"]).append(v)
    return out


def candidates(unit: str, name: str, x: dict[str, list[float]]) -> list[float]:
    areas_sf = x["area_sf"] + [v * 9 for v in x["area_sy"]] + [v * 43560 for v in x["acres"]]
    lens = x["len_ft"]
    pairs = [lens[i] * lens[j] for i in range(len(lens)) for j in range(i + 1, len(lens))]
    c: list[float] = []
    area_sum = [sum(areas_sf)] if len(areas_sf) > 1 else []
    if unit == "SY":
        c += [a / 9 for a in areas_sf + pairs + area_sum]
    elif unit == "SQFT":
        c += areas_sf + pairs + area_sum
    elif unit == "ACR":
        c += [a / 43560 for a in areas_sf + pairs]
    elif unit == "CY":
        c += [a * d / 27 for a in areas_sf + pairs for d in x["depth_ft"]]
        c += x["cy"] + ([sum(x["cy"])] if len(x["cy"]) > 1 else [])
    elif unit == "TON":
        if re.search(r"hma|asphalt|superpave|base|mix", name, re.I):
            c += [a * d * DENSITY_LB_CF / 2000 for a in areas_sf + pairs for d in x["depth_ft"]]
        c += x["ton"] + ([sum(x["ton"])] if len(x["ton"]) > 1 else [])
    elif unit == "LF":
        c += [l * k for l in lens for k in (1, 2, 3, 4)]
    elif unit == "GAL":
        c += [r * a / 9 for r in x["rate_gal_sy"] for a in areas_sf]
    elif unit == "MILE":
        c += x["miles"] + ([sum(x["miles"])] if len(x["miles"]) > 1 else [])
    return [v for v in c if v and v > 0]


def relevant_text(item: str, context: str, n_items: int) -> str:
    """With several schedule lines, only use sentences that share a content word with the item."""
    if n_items <= 1:
        return context
    words = {w for w in strip_item_no(item).split() if len(w) > 3}
    sents = re.split(r"(?<=\.)\s+", context)
    return " ".join(s for s in sents if words & set(re.findall(r"\w+", s.lower())))


def flag(item: str, ftype: str, reason: str, suggested=None, unit=None, conf=0.6, evidence=None) -> dict:
    return {"item": item, "flag_type": ftype, "suggested_value": suggested, "suggested_unit": unit,
            "reason": reason, "evidence": evidence or [], "confidence": conf}


def detect(packet: dict) -> dict:
    sched = packet["schedule_items"]
    ctx = packet.get("plan_context") or ""
    wd = num(packet.get("working_days"))
    flags: list[dict] = []

    seen: dict[str, str] = {}
    for line in sched:
        name, unit, qty = line["item"], unit_of(line["unit"]), num(line["quantity"])
        lname = name.lower()

        # 2. unit table
        for pat, allowed in UNIT_TABLE:
            if re.search(pat, lname):
                if unit and unit not in {unit_of(a) for a in allowed}:
                    flags.append(flag(name, "unit_of_measure", f"{unit} is unusual for this item; expected {'/'.join(sorted(allowed))}.",
                                      unit=sorted(allowed)[0], conf=0.7))
                break

        # 3. placeholder
        if qty == 1 and unit in PLACEHOLDER_UNITS:
            flags.append(flag(name, "placeholder_quantity", f"Quantity 1 on a {unit} item looks like a placeholder.", conf=0.7))

        # 4. duplicates
        key = strip_item_no(name)
        if key and key in seen:
            flags.append(flag(name, "duplicate_item", f"Same item as '{seen[key]}'.", conf=0.7))
        seen.setdefault(key, name)

        # 5. time items
        if wd and qty is not None:
            if unit == "WDAY" and re.search(r"time.related overhead|\btro\b", lname) and qty != wd:
                flags.append(flag(name, "quantity_vs_duration", f"TRO is {qty:g} WDAY but the contract has {wd:g} working days.",
                                  suggested=f"{wd:g}", unit="WDAY", conf=0.8))
            if unit == "MO" and "barricades" in lname and qty < math.ceil(wd / 22):
                need = math.ceil(wd / 22)
                flags.append(flag(name, "quantity_vs_duration", f"{qty:g} MO is short for {wd:g} working days (about {need} months).",
                                  suggested=str(need), unit="MO", conf=0.7))

        # 6. missing quantity
        if qty is None and unit != "LS":
            flags.append(flag(name, "needs_plan_review", "No quantity is given for this item.", conf=0.5))

        # 1. area / coverage math
        if qty is not None and qty != 1 and unit:
            x = extract(relevant_text(name, ctx, len(sched)))
            cands = candidates(unit, name, x)
            if cands and all(abs(qty - c) / c > TOLERANCE for c in cands):
                best = min(cands, key=lambda c: abs(qty - c) / c)
                flags.append(flag(name, "quantity_discrepancy",
                                  f"Plan figures imply about {best:,.4g} {unit}; schedule lists {qty:g}.",
                                  suggested=f"{float(f'{best:.4g}'):g}" if best < 1e6 else f"{round(best)}", unit=unit, conf=0.6,
                                  evidence=[f"{len(cands)} candidate calculation(s) from plan context"]))

    return {"rfi_id": packet["rfi_id"], "flags": flags,
            "price_context": {"item": None, "low": None, "typical": None, "high": None, "unit": None}}
