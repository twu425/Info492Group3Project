"""Map pin per row, taken only from input_ columns (Step 3 + user decision 2026-12-02: pin every row).

pin_source:
  district - Caltrans row; median lat/lng of that district's DB contracts
  county   - a California county named in agency/scope/plan context; median of that county's DB contracts
  synthetic_district - synthetic California row; district chosen by hashing the rfi_id into
             SYNTHETIC_DISTRICTS (the districts the real Caltrans rows use), then that district's median point
             (user decision 2026-12-02, replaces the District 4 fallback for these rows)
  fallback - everything else (out-of-state real, synthetic and twin rows): District 4 point
"""
from __future__ import annotations

import hashlib
import json
import re
import statistics
from collections import Counter

from common import CONFIG, db_connect, load_rows

FALLBACK_DISTRICT = 4
SYNTHETIC_DISTRICTS = [5, 6, 9, 10]


def hashed_district(rfi_id: str) -> int:
    h = int(hashlib.sha256(rfi_id.encode()).hexdigest(), 16)
    return SYNTHETIC_DISTRICTS[h % len(SYNTHETIC_DISTRICTS)]

COUNTY_CODES = {
    "Alameda": "ALA", "Alpine": "ALP", "Amador": "AMA", "Butte": "BUT", "Calaveras": "CAL", "Colusa": "COL",
    "Contra Costa": "CC", "Del Norte": "DN", "El Dorado": "ED", "Fresno": "FRE", "Glenn": "GLE",
    "Humboldt": "HUM", "Imperial": "IMP", "Inyo": "INY", "Kern": "KER", "Kings": "KIN", "Lake": "LAK",
    "Lassen": "LAS", "Los Angeles": "LA", "Madera": "MAD", "Marin": "MRN", "Mariposa": "MPA",
    "Mendocino": "MEN", "Merced": "MER", "Modoc": "MOD", "Mono": "MNO", "Monterey": "MON", "Napa": "NAP",
    "Nevada": "NEV", "Orange": "ORA", "Placer": "PLA", "Plumas": "PLU", "Riverside": "RIV",
    "Sacramento": "SAC", "San Benito": "SBT", "San Bernardino": "SBD", "San Diego": "SD",
    "San Francisco": "SF", "San Joaquin": "SJ", "San Luis Obispo": "SLO", "San Mateo": "SM",
    "Santa Barbara": "SB", "Santa Clara": "SCL", "Santa Cruz": "SCR", "Shasta": "SHA", "Sierra": "SIE",
    "Siskiyou": "SIS", "Solano": "SOL", "Sonoma": "SON", "Stanislaus": "STA", "Sutter": "SUT",
    "Tehama": "TEH", "Trinity": "TRI", "Tulare": "TUL", "Tuolumne": "TUO", "Ventura": "VEN", "Yolo": "YOL",
    "Yuba": "YUB",
}


def median_point(rows: list[tuple[float, float]]) -> dict:
    return {"lat": round(statistics.median(r[0] for r in rows), 5),
            "lng": round(statistics.median(r[1] for r in rows), 5), "n_contracts": len(rows)}


def district_of(contract_no: str) -> int | None:
    m = re.match(r"^\s*(\d{2})[-A]", contract_no or "")
    return int(m.group(1)) if m else None


def county_named(text: str) -> str | None:
    for name in sorted(COUNTY_CODES, key=len, reverse=True):
        if re.search(rf"\b{re.escape(name)} County\b", text or ""):
            return name
    return None


def build_tables() -> tuple[dict, dict]:
    con = db_connect()
    by_d, by_c = {}, {}
    for d, c, lat, lng in con.execute("select district, county, lat, lng from contracts where lat is not null"):
        by_d.setdefault(d, []).append((lat, lng))
        by_c.setdefault(c, []).append((lat, lng))
    return ({str(d): median_point(v) for d, v in sorted(by_d.items())},
            {c: median_point(v) for c, v in sorted(by_c.items()) if c})


def pin_for(row: dict, districts: dict, counties: dict) -> dict:
    if row["input_agency"] == "Caltrans":
        d = district_of(row["input_contract_no"])
        if d is not None and str(d) in districts:
            p = districts[str(d)]
            return {"lat": p["lat"], "lng": p["lng"], "pin_source": "district", "pin_detail": f"District {d}"}
    name = county_named(f"{row['input_agency']} {row['input_project_scope']} {row['input_plan_context']}")
    if name and COUNTY_CODES[name] in counties:
        p = counties[COUNTY_CODES[name]]
        return {"lat": p["lat"], "lng": p["lng"], "pin_source": "county", "pin_detail": f"{name} County"}
    if row["source_type"] == "synthetic" and row["input_state"] == "CA":
        d = hashed_district(row["rfi_id"])
        p = districts[str(d)]
        return {"lat": p["lat"], "lng": p["lng"], "pin_source": "synthetic_district", "pin_detail": f"District {d}"}
    p = districts[str(FALLBACK_DISTRICT)]
    return {"lat": p["lat"], "lng": p["lng"], "pin_source": "fallback", "pin_detail": f"District {FALLBACK_DISTRICT}"}


def load_pins() -> dict[str, dict]:
    return json.loads((CONFIG / "pin_table.json").read_text())["rows"]


def main() -> None:
    districts, counties = build_tables()
    rows = {r["rfi_id"]: pin_for(r, districts, counties) for r in load_rows()}
    out = CONFIG / "pin_table.json"
    out.write_text(json.dumps({"fallback_district": FALLBACK_DISTRICT,
                               "synthetic_districts": SYNTHETIC_DISTRICTS,
                               "synthetic_hash": "sha256(rfi_id) mod len(synthetic_districts)",
                               "districts": districts,
                               "counties": counties, "rows": rows}, indent=1))
    print(f"wrote {out}")
    print("district points:")
    for d, p in districts.items():
        print(f"  D{d:>2}: {p['lat']:.4f}, {p['lng']:.4f}  ({p['n_contracts']} contracts)")
    src = load_rows()
    print("pin_source by source_type:",
          dict(Counter((r["source_type"], rows[r["rfi_id"]]["pin_source"]) for r in src)))
    print("synthetic CA districts:", dict(Counter(v["pin_detail"] for v in rows.values()
                                                  if v["pin_source"] == "synthetic_district")))
    print("fallback by source_type:", dict(Counter(r["source_type"] for r in src
                                                   if rows[r["rfi_id"]]["pin_source"] == "fallback")))
    print("county pins:", {k: v["pin_detail"] for k, v in rows.items() if v["pin_source"] == "county"})


if __name__ == "__main__":
    main()
