# BidGrid RFI benchmark report

Agent model: `claude-haiku-5-5`. The live BidGrid route uses `claude-sonnet-5-5`, so these results measure BidGrid's prompt, tools and data on the benchmark model, not the production model.

Runs used:

- `2026-12-02_detect_full_real`
- `2026-12-02_detect_full_synthetic`
- `2026-12-02_detect_llm_only_real`
- `2026-12-02_detect_llm_only_synthetic`
- `2026-12-02_detect_rules_real`
- `2026-12-02_detect_rules_synthetic`

## 1. Headline

Recall = FLAG rows correct by majority vote (2 of 3 runs). Control failures = NO_FLAG rows flagged in 2 of 3 runs. Numeric = flags within ±20% of the confirmed value, over all eligible runs.

| Condition | Split | FLAG recall | 95% CI | Control failures | Numeric |
|---|---|---|---|---|---|
| full | real | 24/36 (67%) | 50–80% | 0/3 (0%) | 18/39 (46%) |
| full | real_twin | – | – | 6/9 (67%) | – |
| full | synthetic | 35/44 (80%) | 65–89% | 1/12 (8%) | 73/105 (70%) |
| llm_only | real | 24/36 (67%) | 50–80% | 0/3 (0%) | 16/39 (41%) |
| llm_only | real_twin | – | – | 5/9 (56%) | – |
| llm_only | synthetic | 34/44 (77%) | 63–87% | 0/12 (0%) | 77/105 (73%) |
| rules | real | 12/36 (33%) | 20–50% | 1/3 (33%) | 12/39 (31%) |
| rules | real_twin | – | – | 2/9 (22%) | – |
| rules | synthetic | 22/44 (50%) | 36–64% | 0/12 (0%) | 42/105 (40%) |

Mode B (answers) was dropped for budget (2026-12-02).

## 2. Pass bar

| Criterion | Result | Met? |
|---|---|---|
| Recall: Full BidGrid ≥ 26 of 36 real FLAG rows | 24 of 36 | not met |
| Margin over LLM only ≥ 4 rows | +0 | not met |
| Margin over Rules only ≥ 4 rows | +12 | met |
| Synthetic controls: ≤ 1 of 12 fail | 1 of 12 | met |
| Real controls: ≤ 2 of 12 fail | 6 of 12 | not met |

**Pass bar not met.**

The bar rests on 36 rows. Wilson 95% intervals: Full 50–80%, LLM only 50–80%, Rules 20–50%. A 4-row margin is about 11 percentage points and is still small relative to these intervals.

### Caltrans vs out-of-state

20 of the 36 real FLAG rows are out of state (TxDOT, Ohio DOT, Mississippi DOT, MaineDOT), with no comparables in the DB, since bidgrid.db holds only Caltrans contracts.

| Condition | California FLAG recall | Out-of-state FLAG recall |
|---|---|---|
| full | 8/16 (50%) | 16/20 (80%) |
| llm_only | 9/16 (56%) | 15/20 (75%) |
| rules | 7/16 (44%) | 5/20 (25%) |

Margins (Full minus baseline, rows):

- vs llm_only: California -1, out-of-state +1
- vs rules: California +1, out-of-state +11

### Secondary results (not in the pass bar)

| Condition | All 72 real rows correct | Recall, real FLAG rows with good/thin coverage |
|---|---|---|
| full | 41/72 (57%) | 7/15 (47%) |
| llm_only | 48/72 (67%) | 8/15 (53%) |
| rules | 21/72 (29%) | 7/15 (47%) |

## 3. Breakdowns (real rows unless noted; accuracy = correct by majority vote, all expected actions)

### By fit

| fit | full | llm_only | rules |
|---|---|---|---|
| partial | 13/31 (42%) | 20/31 (65%) | 7/31 (23%) |
| strong | 28/41 (68%) | 28/41 (68%) | 14/41 (34%) |

### By check_method

| check_method | full | llm_only | rules |
|---|---|---|---|
| area_math | 10/10 (100%) | 10/10 (100%) | 5/10 (50%) |
| coverage_math | 3/4 (75%) | 2/4 (50%) | 1/4 (25%) |
| duplicate_check | 1/2 (50%) | 1/2 (50%) | 2/2 (100%) |
| historical_qty_range | 1/2 (50%) | 1/2 (50%) | 1/2 (50%) |
| item_code_history | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) |
| item_presence | 4/11 (36%) | 4/11 (36%) | 0/11 (0%) |
| item_presence; price_range | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) |
| item_scope_history | 3/7 (43%) | 7/7 (100%) | 2/7 (29%) |
| paired_item_check | 1/1 (100%) | 1/1 (100%) | 0/1 (0%) |
| placeholder_qty | 1/1 (100%) | 1/1 (100%) | 1/1 (100%) |
| plan_reference_needed | 5/9 (56%) | 4/9 (44%) | 4/9 (44%) |
| price_range | 2/6 (33%) | 4/6 (67%) | 0/6 (0%) |
| price_range_small_qty | 1/2 (50%) | 1/2 (50%) | 0/2 (0%) |
| production_rate | 4/9 (44%) | 7/9 (78%) | 1/9 (11%) |
| schedule_completeness | 0/2 (0%) | 0/2 (0%) | 2/2 (100%) |
| site_condition_adjustment | 1/1 (100%) | 1/1 (100%) | 0/1 (0%) |
| unit_lookup | 3/3 (100%) | 3/3 (100%) | 1/3 (33%) |

### By comparable_coverage

| comparable_coverage | full | llm_only | rules |
|---|---|---|---|
| good | 17/35 (49%) | 19/35 (54%) | 11/35 (31%) |
| none | 22/33 (67%) | 27/33 (82%) | 8/33 (24%) |
| thin | 2/4 (50%) | 2/4 (50%) | 2/4 (50%) |

### By agency_group

| agency_group | full | llm_only | rules |
|---|---|---|---|
| Caltrans | 20/42 (48%) | 25/42 (60%) | 14/42 (33%) |
| other | 21/30 (70%) | 23/30 (77%) | 7/30 (23%) |

### By pin_source

| pin_source | full | llm_only | rules |
|---|---|---|---|
| county | 1/3 (33%) | 2/3 (67%) | 0/3 (0%) |
| district | 20/42 (48%) | 25/42 (60%) | 14/42 (33%) |
| fallback | 20/27 (74%) | 21/27 (78%) | 7/27 (26%) |

### By clarity (synthetic only)

| clarity | full | llm_only | rules |
|---|---|---|---|
| specific | 47/61 (77%) | 45/61 (74%) | 32/61 (52%) |
| vague | 3/5 (60%) | 3/5 (60%) | 3/5 (60%) |

## 4. Run-to-run variation

| Condition | Split | Rows split 2–1 or 1–2 | Correct runs, min–max across run 1/2/3 |
|---|---|---|---|
| full | real | 30 of 72 | 41–42 of 72 |
| full | real_twin | 4 of 9 | 2–5 of 9 |
| full | synthetic | 10 of 66 | 48–51 of 66 |
| llm_only | real | 20 of 72 | 44–48 of 72 |
| llm_only | real_twin | 5 of 9 | 3–7 of 9 |
| llm_only | synthetic | 5 of 66 | 47–48 of 66 |
| rules | real | 0 of 72 | 21–21 of 72 |
| rules | real_twin | 0 of 9 | 7–7 of 9 |
| rules | synthetic | 0 of 66 | 35–35 of 66 |

## 5. Real FLAG rows Full BidGrid missed

| Row | Agency | Coverage | Reason |
|---|---|---|---|
| R-002 | Caltrans | good | no flag |
| R-004 | Caltrans | good | wrong flag type |
| R-008 | Caltrans | good | wrong flag type |
| R-010 | Caltrans | good | wrong item |
| R-019 | Caltrans | good | wrong flag type |
| R-020 | Caltrans | good | no flag |
| R-036 | Caltrans | good | no flag |
| R-045 | Caltrans | good | wrong flag type |
| R-055 | other | none | no flag; no comparables |
| R-059 | other | none | wrong item |
| R-061 | other | none | wrong item |
| R-063 | other | none | wrong item |

## 6. Off-target flags on real rows

165 off-target flags on real FLAG/PARTIAL/INFORM rows ({'full': 60, 'llm_only': 54, 'rules': 51}). Not counted as false alarms; listed in `results/offtarget_flags_real.csv` for hand review.

## Observations

Hand notes written after the test run. Nothing was changed after the freeze.

**Historical data didn't help on this test set.**
- On the 36 real FLAG rows, Full BidGrid and LLM only both scored 24.
- On the 16 California FLAG rows, where the DB has comparables, Full got 8 and LLM only 9.
- Across all 72 real rows, Full got 41 correct and LLM only 48.
- The whole gap is on INFORM and PARTIAL rows:

  | Expected action | Real rows | Full | LLM only |
  |---|---|---|---|
  | INFORM | 18 | 6 | 11 |
  | PARTIAL | 15 | 8 | 10 |
  | FLAG | 36 | 24 | 24 |
  | NO_FLAG | 3 | 3 | 3 |

**Why Full loses INFORM rows.**
- Full left `price_context` empty in 17 of 54 INFORM runs. When its comparable search found nothing, it declined to quote prices, which is BidGrid's own rule.
- LLM only filled a price range in all 54 runs, from general knowledge, with no data behind it. The INFORM criterion rewards any filled range, so it favors guessing.

**Item codes reused over the years.**
- The 2023 RFI rows R-004 and T-001 give compost as code 210350. In the 2026 DB, 210350 is FIBER ROLLS and compost is 210610.
- Full noticed this from the data and flagged the code mismatch (`needs_plan_review`, suggesting 210610) in all 3 runs on both rows.
- That cost R-004 (the wrong flag type for the quantity error) and failed the T-001 control. LLM only, with no DB, didn't see it.

**Twin controls (Full failed 6 of 9).**
- T-001: the code mismatch above.
- T-008: in all 3 runs, both LLM conditions flagged removing 150 SY of existing base, which appears in the plan facts but has no pay line. The twin may not be fully clean: **worth a look before reusing it as a control.**
- T-005, T-007 and T-009: hedging `needs_plan_review` flags on the target item.
- T-002: flagged a missing pay item for driving new dolphin piling.

**Run-to-run noise is high for Full on real rows.**
- 30 of 72 rows split 2–1 or 1–2, against 20 of 72 for LLM only.
- With 36 rows in the bar, the 95% intervals for Full and LLM only are both 50–80%.

**Matching misses synonyms.**
- The fuzzy matcher misses synonym item names, such as "Ledge removal at footings" for "Structural rock excavation". This affects both LLM conditions alike.

**Sonnet spot-check.**
- On the 10 pre-selected rows, Sonnet got 6 and Haiku 4. Sonnet additionally caught R-059 and R-061 (Mississippi missing pay items).
- This is too small to compare models. The pass-bar result could differ on the live model.

## 7. Bugs fixed after the freeze

None.

## Sonnet spot-check (not in the pass bar)

Full BidGrid on `claude-sonnet-5-5` (the live product's model), 1 run each, on the 10 real FLAG rows fixed in `config/spotcheck.json`, against the Haiku majority vote on the same rows (`2026-12-02_detect_full_real_sonnet_spotcheck`).

| Row | State | Haiku (majority of 3) | Sonnet (1 run) |
|---|---|---|---|
| R-005 | CA | correct | correct |
| R-008 | CA | missed | missed |
| R-010 | CA | missed | missed |
| R-020 | CA | missed | missed |
| R-045 | CA | missed | missed |
| R-050 | ME | correct | correct |
| R-052 | OH | correct | correct |
| R-059 | MS | missed | correct |
| R-061 | MS | missed | correct |
| R-066 | TX | correct | correct |

Sonnet 6 of 10; Haiku 4 of 10 on the same rows. Ten rows and one Sonnet run are far too few for a model comparison; this only shows whether the Haiku result is badly off for the live model.

## Spend

| Run | Condition | Model | Jobs | Cost |
|---|---|---|---|---|
| `2026-12-02_detect_full_synthetic_tune1` | full | claude-haiku-5-5 | 66 | $0.178 |
| `2026-12-02_detect_llm_only_synthetic_tune1` | llm_only | claude-haiku-5-5 | 66 | $0.041 |
| `2026-12-02_detect_full_synthetic_tune2` | full | claude-haiku-5-5 | 66 | $0.156 |
| `2026-12-02_detect_llm_only_synthetic_tune2` | llm_only | claude-haiku-5-5 | 66 | $0.033 |
| `2026-12-02_detect_full_synthetic_tune3` | full | claude-haiku-5-5 | 66 | $0.169 |
| `2026-12-02_detect_llm_only_synthetic_tune3` | llm_only | claude-haiku-5-5 | 66 | $0.034 |
| `2026-12-02_detect_full_synthetic` | full | claude-haiku-5-5 | 198 | $0.474 |
| `2026-12-02_detect_llm_only_synthetic` | llm_only | claude-haiku-5-5 | 198 | $0.099 |
| `2026-12-02_detect_full_real` | full | claude-haiku-5-5 | 243 | $0.585 |
| `2026-12-02_detect_llm_only_real` | llm_only | claude-haiku-5-5 | 243 | $0.149 |
| `2026-12-02_detect_full_real_sonnet_spotcheck` | full | claude-sonnet-5-5 | 10 | $0.376 |

Total against the $4 budget: **$2.29**. Before the budget was set, two 5-row cost checks used about $0.52 (Sonnet $0.49, Haiku $0.03).

## Cost and time

| Run | Records | Cost | Mean seconds |
|---|---|---|---|
| `2026-12-02_detect_full_real` | 243 | $0.59 | 11.0 |
| `2026-12-02_detect_full_synthetic` | 198 | $0.47 | 10.1 |
| `2026-12-02_detect_llm_only_real` | 243 | $0.15 | 5.7 |
| `2026-12-02_detect_llm_only_synthetic` | 198 | $0.10 | 4.7 |
| `2026-12-02_detect_rules_real` | 243 | $0.00 | 0.0 |
| `2026-12-02_detect_rules_synthetic` | 198 | $0.00 | 0.0 |
