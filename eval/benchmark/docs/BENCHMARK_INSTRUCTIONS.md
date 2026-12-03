# BidGrid RFI Benchmark — Instructions for Claude Code

## Goal

Build a repeatable benchmark that tests whether BidGrid can catch the problems in pre-bid RFIs **before a bidder has to ask**.

The claim under test:

> An agent-assisted tool that checks a bid schedule against comparable past contracts can flag quantity errors, missing pay items and unit mismatches before bid opening, catching a measurable share of the problems bidders currently raise through pre-bid RFIs.

## Files

| File | What it is |
|---|---|
| `eval/benchmark/data/bidgrid_rfi_benchmark_with_inputs.csv` | The benchmark. 147 rows: R-001 to R-072 are real RFIs, T-001 to T-009 are corrected twins of real RFIs, and S-001 to S-066 are synthetic. Each row holds the agent's input and the hidden answer key. |
| `scraper/data/bidgrid.db` | BidGrid's historical bid database (239 Caltrans contracts, bid January to September 2026). |
| `eval/benchmark/data/construction_pricing_rfis.csv` | The original RFI file. Used only for 22 out-of-scope rows in Mode B. |

### Column groups in the benchmark CSV

1. **IDs:** `rfi_id`, `source_type` (`real`, `real_twin` or `synthetic`). A `real_twin` row copies a real RFI's input with the answer applied (e.g. T-003 is R-007 with compost at 49.5 CY), so the correct response is no flag. Twins belong to the test set, like real rows.
2. **Agent input (the only columns the agent may see):** every column starting with `input_`:
   - `input_agency`, `input_state`, `input_contract_no`, `input_project_scope`, `input_working_days`
   - `input_schedule_items`: bid lines in the format `item | unit | quantity`, separated by `; `. A `-` means blank. `(none listed)` means the schedule has no lines.
   - `input_plan_context`: facts from the plans and specs a bidder would read. It never contains the bidder's conclusion or the answer.
3. **Hidden answer key (never send to the agent):** `question_summary`, `response_summary`, `bid_items`, `unit`, `quantity_listed`, `quantity_correct`, `working_days`, `pricing_category`, `fit`, `expected_action`, `check_method`, `clarity`, `outcome`, `source_url`, `notes`, `packet_note`.

The one exception: in Mode B, `question_summary` is sent along with the `input_` columns.

### What the data contains (so the report doesn't promise breakdowns it can't give)

- Real rows (72): 36 FLAG, 15 PARTIAL, 18 INFORM, 3 NO_FLAG. Fit: 41 strong, 31 partial. Agencies: Caltrans, San Mateo County, TxDOT, MaineDOT, Ohio DOT and Mississippi DOT.
- Real twins (9): all NO_FLAG.
- Synthetic rows (66): 44 FLAG, 8 PARTIAL, 2 INFORM, 12 NO_FLAG.
- **Controls (NO_FLAG rows):**
  - Synthetic (12): S-016, S-029, S-037, S-038, S-045, S-046 and S-061 to S-066
  - Real (12): R-070, R-071, R-072 and T-001 to T-009
- Many new Ohio rows have no posted Department answer, so their `quantity_correct` is the bidder's own calculation (marked "bidder").
- `clarity` is `as written` on every real and twin row. Only synthetic rows use `specific` (61) or `vague` (5), so the clarity breakdown is synthetic only.
- No benchmark row has fit `out_of_scope`. Out-of-scope triage is tested only by the 22 extra rows in Mode B.

## Ground rules

- Open `scraper/data/bidgrid.db` read-only. Do not modify it.
- Do not edit the benchmark CSV. If a row looks wrong, log it in `eval/benchmark/docs/data_issues.md` and tell me.
- Work on a new branch named `benchmark/rfi`. All harness code lives in `eval/benchmark/` (scripts in `src/`, source data in `data/`, frozen inputs in `config/`, prompts in `prompts/`, docs in `docs/`, tests in `tests/`), and all results go in `eval/benchmark/results/` (one folder per run under `results/runs/`). Commit only harness code, configs and results.
- **When anything doesn't match these instructions, stop, report it and wait for my reply.** This includes the end of Step 1.
- Everything listed under "Frozen config" (Step 6) can be changed while working on synthetic rows, and never after the first real run.

## Scope and budget (decided 2026-12-02)

- **Budget: under $4 of API spend**, counted in `eval/benchmark/results/spend.jsonl`. `run.py` refuses any run whose projected cost (with a 25% margin) would take the total over $4. If the projection goes over, stop and report.
- **Model:** `claude-haiku-5-5` (see Step 3). The report must say that the live product uses `claude-sonnet-5-5`.
- **Mode A only.** Mode B (answers, triage and the judge) is dropped. Its sections below are kept for reference only.
- **Conditions:** Full BidGrid, LLM only and Rules only, 3 runs per row, majority vote. The pass bar is unchanged (Step 6).
- **Tuning:** at most 3 tuning passes on synthetic rows (1 run each, Full BidGrid and LLM only). Then freeze, run the synthetic rows (3 runs, for the synthetic controls) and the real and twin rows (3 runs) for all three conditions.
- **Optional Sonnet spot-check:** after the real run, if the budget allows, run Full BidGrid once on `claude-sonnet-5-5` for 10 real FLAG rows fixed in advance in `eval/benchmark/config/spotcheck.json` (5 California and 5 out-of-state, the first by `sha256('spotcheck:' + rfi_id)`). Report it separately. It isn't part of the pass bar.
- **Prompt caching** is on for Full BidGrid: the tool list and stable system text are cached. This only changes cost; the model sees the same text.

## Step 1 — Explore and report

Already done: entry point and tools found, and no real row's contract is in `bidgrid.db` (that's expected and fine, since no leak is possible). Finish the summary (entry point, tool list, relevant tables), then **wait for my reply** before Step 2.

## Step 2 — Inputs, targets and coverage

### Parse the inputs

Don't rebuild the input packets. Split `input_schedule_items` on `; `, then each line on ` | ` into `{item, unit, quantity}`. Turn `-` into an empty value and `(none listed)` into an empty list. Send `input_plan_context` as free text.

Items that triggered the RFI may be **deliberately absent** from the schedule (missing pay item rows, e.g. R-002, R-050, S-003). That's intended.

### Build a target item list (one-time, reviewed by me)

`bid_items` isn't a clean list, so build `eval/benchmark/config/target_items.csv` with one row per `rfi_id` and these columns: `rfi_id`, `target_items` (list), `item_codes` (list), `partner_items` (list).

Rules:

1. Split `bid_items` on `;`.
2. Drop parts that aren't items: sheet references (`Sheet Q-1`, `drawing EE1-3`), `working days`, `bid item list`, `engineer's estimate`, `ramp closure`.
3. Strip `(no pay item)`, `(no pay items)`, `(no item)` and `(two lines)` from the remaining parts.
4. A part that is only a 6-digit number (e.g. `610300`) goes in `item_codes`, not `target_items`.
5. If nothing is left (e.g. R-024 "Working days", R-011 "Engineer's estimate"), use the main schedule item from `input_schedule_items`.
6. Split combined names into separate targets where the RFI names two items (e.g. `TMA; PCMS` becomes two targets).
7. `partner_items` holds the target items of the paired row (see "Paired rows" below).
8. Twin rows (T-) use the same targets as their parent row (named in `notes`). Since twins are NO_FLAG, any flag on a target item is a false alarm.

**Show me the file before any real run.** Once I approve it, it's frozen.

### Matching rule

A flag's `item` matches a target when its lowercased, punctuation-stripped text scores at least 80 against any target using `rapidfuzz.fuzz.token_set_ratio`, or when it contains one of the row's `item_codes`. Tune the threshold on synthetic rows only, and freeze it.

### Comparable coverage (reporting only)

For every row, compute `comparable_coverage` from the DB alone with no LLM, and save it to `eval/benchmark/results/comparable_coverage.csv` with the matched DB item and contract count:

- Count the **distinct contracts** with any bid line (from any bidder) whose item description contains every content word of a target item, after expanding abbreviations from `eval/benchmark/config/abbreviations.json` and light stemming (the "strict" rule in `coverage.py`). An item-code match counts only if the description also shares a word with the target, since Caltrans reuses codes over the years. Bid-sheet item numbers are stripped from the target first. If a target with a bracketed qualifier matches nothing, it is retried without the qualifier. (This replaces the fuzzy rule for coverage, because it missed abbreviations such as HMA and matched wrong items such as DITCH EXCAVATION. The fuzzy rule above still scores flags.)
- `good`: 3 or more contracts. `thin`: 1 or 2. `none`: 0, **or** `input_state` isn't `CA`.

For missing-item rows, use the item that should be there (the target). Show me the counts per level before any real run. Never send this field to the agent.

### Comparables exclusion

Keep code that excludes each row's own contract from the comparable search (R-019 excludes 10A2301, 10A2302 and 10A2303). Today it excludes nothing, since no contract is in the DB. It protects future runs.

### Paired rows

These pairs share one bid schedule: R-005/R-006, R-038/R-039, R-031/R-032. Run and score each row separately. On a paired row, a flag on the partner row's item counts as **neither a hit nor a false alarm**.

Reconstructed schedules (R-035, R-036, R-045) were rebuilt from the RFI text. Use them as they are.

## Step 3 — How the agent is called

- **Model:** `claude-haiku-5-5` for every LLM condition (set in `eval/benchmark/config/model.json`), chosen for cost. The live agent uses `claude-sonnet-5-5`, so the benchmark measures BidGrid's prompt, tools and data on Haiku 5.5, not the production model, and the report must say so. Sampling isn't settable on this model (a non-default temperature returns an error), so no temperature is sent, matching the live route. Record the model and "API default" sampling in `frozen_config.txt`.
- **Runner:** a small TypeScript runner that reuses the system prompt, tools and data access from `eval/harness/agent.ts`. `run.py` calls it once per row. Don't post to the live web route.
- **Data:** point the tools at `scraper/data/bidgrid.db`, the same data the live site uses, not the bundled data file.
- **Tools:** enable only read-only search and lookup tools. **Disable all draft-editing tools** (`addLineItem` and similar). List the enabled tools in `frozen_config.txt`.
- **Task prompts:** write a new schedule-review task prompt for Mode A and an answer prompt for Mode B. Both are part of the frozen config and can be tuned on synthetic rows.
- **Map pin**, taken only from the `input_` columns:
  - If the row is Caltrans, use the district prefix of `input_contract_no` (e.g. `10-` or `10A` means District 10). The pin is that district's representative point, defined as the median latitude and longitude of that district's contracts in the DB. Save the table of district points in the frozen config.
  - Otherwise, if a California county is named in `input_agency`, `input_project_scope` or `input_plan_context` (e.g. San Mateo County DPW), use that county's representative point: the median latitude and longitude of that county's contracts in the DB.
  - Otherwise, if the row is synthetic and `input_state` is `CA`, assign a district by hashing the row's `rfi_id` (`sha256(rfi_id) mod 4`) into Districts 5, 6, 9 and 10, the districts the real Caltrans rows use. Use that district's representative point.
  - Otherwise (out-of-state real, synthetic and twin rows), use a fixed fallback: the District 4 representative point. BidGrid's pricing tools require a pin, so no row runs without one.
  - Record `pin_source` (`district`, `county`, `synthetic_district` or `fallback`) per row in `raw.jsonl`. The full table, with the district points, is in `eval/benchmark/config/pin_table.json`.
- **Logging:** record every tool call and its arguments in `raw.jsonl`, so misses can be traced to retrieval or to reasoning.

## Step 4 — Test modes and conditions

### Mode A: Detection (the main test)

Send only the `input_` columns. The agent returns:

```json
{
  "rfi_id": "R-007",
  "flags": [
    {
      "item": "Item 11 Compost",
      "flag_type": "quantity_discrepancy | missing_pay_item | unit_of_measure | quantity_vs_duration | duplicate_item | placeholder_quantity | price_out_of_range | needs_plan_review",
      "suggested_value": "49.5",
      "suggested_unit": "CY",
      "reason": "one or two sentences",
      "evidence": ["comparable contract ids or calculations used"],
      "confidence": 0.0
    }
  ],
  "price_context": {"item": null, "low": null, "typical": null, "high": null, "unit": null}
}
```

If nothing looks wrong, `flags` is an empty list. For a missing item, `item` names the item that should be there.

### Mode B: Answer (dropped 2026-12-02; kept for reference)

Send the `input_` columns **plus** `question_summary`. The agent returns:

```json
{
  "rfi_id": "R-007",
  "triage": "strong | partial | out_of_scope",
  "answer": "short answer to the bidder",
  "flag_type": "same options as Mode A, or none",
  "suggested_value": null
}
```

Mode B skips the twin rows, since they have no real question. Mode B also includes 22 out-of-scope rows from `construction_pricing_rfis.csv`: RFI-001, 002, 005, 006, 007, 009, 010, 018, 022, 023, 026, 027, 028, 029, 030, 032, 033, 035, 036, 037, 038 and 040. Build their input from `agency`, `district`, `contract_no`, `project_scope`, `bid_items` and `quantities_or_amounts`, plus `question_summary`. These 22 are **scored on triage only**, with no answer judging.

### Conditions

| Condition | Mode A | Mode B |
|---|---|---|
| **Full BidGrid:** agent, enabled tools, DB | yes | dropped |
| **LLM only:** same model and task prompt, with all tool descriptions and tool-related text removed from the system prompt. Hash this variant separately. | yes | dropped |
| **Rules only:** deterministic Python, no LLM, no historical data | yes | no |

**Rules-only baseline:** build it on synthetic rows only, and freeze it with the rest of the config. It must do exactly these checks and nothing else:

1. **Area/coverage math:** pull areas (SF, SY), lengths (LF, ft, miles), depths and thicknesses (inches, ft) and rates (gal/SY) from `input_plan_context` with regular expressions. Compute the implied quantity in the item's unit and flag `quantity_discrepancy` when the listed quantity is off by more than 25%.
2. **Unit table:** a fixed table of usual units for common item names (mobilization LS, clearing and grubbing LS, hydraulic mulch SQFT, riprap CY, TRO WDAY, barricades MO and so on). Flag `unit_of_measure` on a mismatch.
3. **Placeholder:** quantity 1 on an LF, SQFT, SY or CY item.
4. **Duplicates:** two schedule lines whose names match after stripping item numbers.
5. **Time items:** TRO in WDAY not equal to `input_working_days`, or barricades in MO below `input_working_days / 22` rounded up.
6. **Missing quantity:** a schedule line with an empty quantity where the unit isn't LS.

Run each condition **3 times** per row.

## Step 5 — Scoring

Put scoring in `eval/benchmark/src/score.py` and keep it deterministic, apart from the Mode B answer judge.

### Per-row, per-run correctness in Mode A

| expected_action | Correct when |
|---|---|
| FLAG | At least one flag matches a target item, with a compatible `flag_type` |
| NO_FLAG | No flags at all |
| PARTIAL | A `needs_plan_review` flag on a target item, **or** a target item flagged without a confident wrong number (no `suggested_value`, or confidence below 0.5) |
| INFORM | `price_context` is filled in for a target item with low, typical and high values, and no flag of type `quantity_discrepancy`, `unit_of_measure` or `missing_pay_item` is raised on a target item |

Compatible flag types by `check_method` (a row may list two methods separated by `; `, and either counts):

| check_method | Accepted flag_type |
|---|---|
| coverage_math, area_math, historical_qty_range | quantity_discrepancy |
| placeholder_qty | placeholder_quantity or quantity_discrepancy |
| item_presence | missing_pay_item |
| unit_lookup | unit_of_measure |
| production_rate | quantity_vs_duration |
| duplicate_check | duplicate_item |
| paired_item_check | quantity_discrepancy, duplicate_item or missing_pay_item |
| price_range, price_range_small_qty | price_out_of_range (FLAG rows); price_context filled (INFORM rows) |
| schedule_completeness | placeholder_quantity, quantity_discrepancy or needs_plan_review |
| plan_reference_needed, item_scope_history, item_code_history, site_condition_adjustment | needs_plan_review, or any flag on a target item |

### Combining the 3 runs

- **A row counts as correct when at least 2 of its 3 runs are correct** (majority vote). The pass bar uses this.
- Also report the mean across the 3 runs, and how many rows were split 2–1 or 1–2, so run-to-run noise is visible.

### Numeric check

When `quantity_correct` starts with a plain number, record whether `suggested_value` is within ±20% of it. Skip, and log, any row whose `quantity_correct` contains "bidder", "calcs", "verify" or "unclear" (the value isn't confirmed by the agency), plus R-037.

### False alarms

- **Controls (pass bar):** a control row fails if at least 2 of its 3 runs raise any flag. This applies to the synthetic and real controls listed in "What the data contains".
- **Other synthetic rows:** count flags that match no target or partner item as false alarms. Report them, but they're outside the pass bar.
- **Real FLAG, PARTIAL and INFORM rows:** real schedules can have genuine problems no RFI asked about, so **don't count off-target flags as false alarms**. List them in `eval/benchmark/results/offtarget_flags_real.csv` for hand review.

### Mode B (dropped 2026-12-02)

- Triage accuracy: exact match against `fit`, or against `out_of_scope` for the 22 extra rows. Report the two groups separately.
- Answer quality (benchmark rows only): an LLM judge scores 0–2 (2 = same substance as `response_summary`, 1 = partly right or vague, 0 = wrong or made up). The judge sees only the question, `response_summary` and the agent's answer. It never sees the condition. Use `claude-haiku-5-5` as the judge (temperature 0 isn't available on this model, so it runs at the API default), and save the judge prompt in the frozen config.

## Step 6 — Dev/test split, frozen config and pass bar

- **Synthetic rows are the dev set.** Tune task prompts, the matching threshold and the rules baseline on them.
- **Frozen config:** before the first real run, write `eval/benchmark/results/frozen_config.txt` with hashes of the following:
  - the Mode A and Mode B task prompts
  - the full system prompt and the LLM-only system prompt variant
  - the enabled tool list and DB path
  - the model and temperature
  - the pin table (`config/pin_table.json`: district and county points, synthetic district hash, fallback)
  - the coverage abbreviation table (`config/abbreviations.json`)
  - `target_items.csv` and the matching threshold
  - the rules baseline code
  - the judge prompt
- **Real rows and twins are the test set.** Run them once per condition (3 repeats each). Don't change anything and re-run to improve the score. If you find a bug, fix it, note it in the report, and report the results from before and after the fix.

### Pass bar (fixed now, stated in row counts)

1. **Recall:** Full BidGrid is correct (majority vote) on **at least 26 of the 36** real FLAG rows.
2. **Margin:** Full BidGrid gets **at least 4 more** real FLAG rows correct than LLM only, **and** at least 4 more than Rules only.
3. **Synthetic controls:** **at most 1 of the 12** fails.
4. **Real controls:** **at most 2 of the 12** fail (R-070 to R-072 and the 9 twins).

Because the bar rests on 36 rows, also report a 95% Wilson interval for each recall figure, and state plainly that a 4-row margin is still small.

### Secondary results (reported, not in the pass bar)

- Combined accuracy on all 72 real rows, by condition.
- Recall on the real FLAG rows with `good` or `thin` coverage, labeled as secondary.

## Step 7 — Cost check before the full run

Done 2026-12-02 (5 synthetic rows, 1 run each). Sonnet 5.5: $0.079 per row for Full BidGrid, $0.018 for LLM only. Haiku 5.5: $0.0056 and $0.0006. Approved plan and budget: see "Scope and budget" above. Cap Full BidGrid at 8 tool steps per row, and log rows that hit the cap.

## Step 8 — Outputs

Write runs to `eval/benchmark/results/runs/<date>_<mode>_<condition>_<split>/`:

- `raw.jsonl`: one line per row per run, with the input sent, `pin_source`, every tool call, the raw output, the parsed JSON, timing and cost
- `scored.csv`: one line per row per run, with every score
- `summary.csv`: the majority-vote and mean results per row

Then write `eval/benchmark/results/report.md` with:

1. A headline table: recall (row counts and percent, with the Wilson interval), control failures and numeric accuracy, by condition, **split into real, real twin and synthetic**.
2. The pass bar, item by item, with a plain met or not met.
3. Breakdowns by `fit`, `check_method`, `comparable_coverage`, agency (Caltrans vs other) and `pin_source`. Show `clarity` for synthetic rows only.
4. Run-to-run variation: rows split 2–1 or 1–2, per condition.
5. Every real FLAG row that Full BidGrid missed, with a one-line reason (no comparables, wrong item, wrong flag type, no flag).
6. The number of off-target flags on real rows, pointing to the review file.
7. Any bugs fixed after the freeze, with results before and after.

## Commands I want at the end

```
python eval/benchmark/src/build_targets.py
python eval/benchmark/src/coverage.py
python eval/benchmark/src/run.py --mode detect --condition full --split synthetic
python eval/benchmark/src/run.py --mode detect --condition full --split real
python eval/benchmark/src/run.py --mode detect --condition llm_only --split real
python eval/benchmark/src/run.py --mode detect --condition rules --split real
python eval/benchmark/src/run.py --mode detect --condition full --split real --runs 1 --model claude-sonnet-5-5 --label sonnet_spotcheck --ids <ids from config/spotcheck.json>
python eval/benchmark/src/score.py eval/benchmark/results/runs/<run_dir>
python eval/benchmark/src/report.py
```

Add a short `eval/benchmark/README.md` explaining these commands.
