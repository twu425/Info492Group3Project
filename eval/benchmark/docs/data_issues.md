# Data issues and decisions

The benchmark CSV is not edited. Issues are logged here.

## Data

- **R-060, S-056, S-059**: `input_plan_context` states the correct total outright (e.g. "recap tables ... total 295.5 CY"). Allowed, since it's a plan fact rather than a conclusion, but these rows are easy and inflate area/coverage-math results.
- **R-011, R-012, R-013, R-014, R-024, R-027**: `bid_items` has no item (only "Engineer's estimate", "Working days" or "bid item list"), so Step 2 rule 5 applies. R-012 (3 schedule lines) and R-024 (fence vs gates) are ambiguous; the first schedule line is used pending review.
- **Synthetic rows**: `input_agency` reads `Synthetic (X-style)` and `input_contract_no` reads `SYN-###`, which tells the agent the row is synthetic. The harness masks both (decision below).

## Decisions that extend BENCHMARK_INSTRUCTIONS.md (user, 2026-12-02)

- **Map pin for every row.** BidGrid's pricing tools need a pin. Caltrans real rows get the district median point and San Mateo rows the county median. Synthetic Caltrans-style rows get a county named in the plan context, or else the District 4 point. All other rows get a fixed California fallback (the District 4 point), logged as `pin_source=fallback`.
- **Synthetic labels hidden.** `Synthetic (X-style)` becomes `X`, and `SYN-###` contract numbers are blanked before sending.
- **Temperature.** The live route (`app/api/build/route.ts`) sets no temperature, so the API default of 1.0 is recorded explicitly.

## target_items.csv: additions to the Step 2 rules (approved)

- `(not in contract)` is stripped like `(no pay item)` (R-072, S-066).
- 6-digit codes inside parentheses are also added to `item_codes` (R-004 `210350`, R-025 `560218`; twin T-001 inherits).
- Ranges are expanded to the matching numbered schedule lines: R-035 "Fence items 8-11", R-037 "Items 6-8", R-045 "Items 7-12 ..." (twin T-005 inherits). R-036 "All items" becomes every schedule line.

## target_items.csv approved (2026-12-02), with two changes

- **Rule 5:** when no item is named, every schedule line is a target. R-012 gets all 3 lines, R-024 gets fence and gates. R-023 keeps the fence as its only target.
- **Matching rule:** when a flag and a target both carry an item number or code, they must share one before fuzzy matching counts (`src/common.py: name_matches`). This fixes R-066 (644-6001 vs 644-6004) and the expanded range rows.

## Comparable coverage

- **Item codes are reused over the years.** `210350` is compost in the R-004 RFI (2023) but FIBER ROLLS in the 2026 DB. `610300` is CONCRETE BACKFILL (PIPE TRENCH) in the DB. Matching on code alone overcounts.
- **The Step 2 fuzzy rule misreads DB descriptions in both directions.**
  - It misses abbreviations: HMA, RSP, AFADs, JPCP. R-028 and S-008 (HMA) score `none`, although 144 DB contracts have HOT MIX ASPHALT (TYPE A).
  - It matches unrelated items: "Trench excavation" matches DITCH EXCAVATION (25 contracts; true trench excavation is 1), and "Remove traffic signal equipment" matches REMOVE TRAFFIC STRIPE.
  - A word-subset method with an abbreviation table is proposed in `src/coverage.py --method strict`.
- **20 of 36 real FLAG rows are out of state**, so their coverage is `none` by rule. Historical data can only help on the 16 Caltrans FLAG rows (15 `good` under either method).

## Pins

- The San Mateo rows (R-012, R-013, R-014) name the county only in `input_agency`, so the county search includes the agency field.
- No synthetic row names a county. Synthetic California rows (36) get a district by `sha256(rfi_id) mod 4` over Districts 5, 6, 9 and 10, the districts the real Caltrans rows use (user decision 2026-12-02; replaces the District 4 fallback). Out-of-state rows keep the District 4 fallback. The doc is updated to match.
- Coverage uses the strict rule (user decision 2026-12-02). The abbreviation table is `config/abbreviations.json` and is part of the frozen config.

## Pass bar and report (user, 2026-12-02)

- The pass bar stays exactly as written: at least 26 of 36 real FLAG rows, a margin of at least 4 rows over each baseline, and the control limits. It is not to be adjusted to fit the coverage counts.
- The report adds recall and margins shown separately for Caltrans and out-of-state rows, and states plainly that 20 of the 36 real FLAG rows are out of state, with no comparables in the DB.

## Model (user, 2026-12-02)

- All LLM conditions and the judge use `claude-haiku-5-5` for cost (`config/model.json`, part of the frozen config). The live BidGrid route uses `claude-sonnet-5-5`, so results measure BidGrid's prompt, tools and data on Haiku 5.5, not the production model.
- Neither Haiku 5.5 nor Sonnet 5.5 accepts a non-default temperature, so the judge can't run at temperature 0 as Step 5 asked. It runs at the API default.
- A cost check on Sonnet 5.5 (5 rows; $0.079 per row for Full BidGrid, $0.018 for LLM-only; ~$93 projected) was run before the switch. Its outputs are in `results/runs/2026-12-02_costcheck_sonnet55/`, which `report.py` ignores.

## Tuning on synthetic rows (2026-12-02, 3 passes, 1 run each, Haiku 5.5)

| Pass | Change | Full: FLAG recall / controls failed | LLM only |
|---|---|---|---|
| 1 | Prompts as first written | 36/44 / 6 of 12 | 35/44 / 3 of 12 |
| 2 | Schedule is an excerpt; pin may be a default location (never flag it); follow the agency's unit conventions; narrower `needs_plan_review`; drop flags under 0.5 confidence | 33/44 / 1 of 12 | 36/44 / 0 of 12 |
| 3 | `missing_pay_item` also covers work implied by a condition the plan facts describe; `quantity_vs_duration` defined for time-based items | 35/44 / 1 of 12 | 35/44 / 1 of 12 |

- **Pass 1 control failures** came from four causes:
  - flagging standard items as missing on excerpted schedules
  - hedging `needs_plan_review` flags
  - the fallback District 4 pin, which the agent flagged as "the pin is in California but the agency is Ohio"
  - Caltrans unit conventions applied to an Ohio row
- **Matching rule left unchanged** (threshold 80, no abbreviation expansion). Re-scoring the pass 1 outputs at thresholds 60–85, with and without abbreviations, changed at most 2 rows per condition and added more wrong-line matches.
- **Known limitation:** synonyms that no string matcher catches score as misses for both LLM conditions alike. Examples: "Ledge removal at footings" for "Structural rock excavation", and "Traffic control for lane closures" for "Maintaining traffic". This lowers absolute recall but treats the conditions equally.
- **Prompt caching** (tool list + stable system text) cut Full BidGrid from about $0.0056 to $0.0027 per row. The model sees the same text.
