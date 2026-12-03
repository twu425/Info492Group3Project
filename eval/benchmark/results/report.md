# BidGrid RFI benchmark report

Agent model: `claude-haiku-5-5`; judge: `claude-haiku-5-5`. The live BidGrid route uses `claude-sonnet-5-5`, so these results measure BidGrid's prompt, tools and data on the benchmark model, not the production model.

Runs used:

- `2026-12-02_detect_rules_synthetic`

## 1. Headline

Recall = FLAG rows correct by majority vote (2 of 3 runs). Control failures = NO_FLAG rows flagged in 2 of 3 runs. Numeric = flags within ±20% of the confirmed value, over all eligible runs.

| Condition | Split | FLAG recall | 95% CI | Control failures | Numeric |
|---|---|---|---|---|---|
| rules | synthetic | 22/44 (50%) | 36–64% | 0/12 (0%) | 42/105 (40%) |

Mode B (answers) was dropped for budget (2026-12-02).

## 2. Pass bar

| Criterion | Result | Met? |
|---|---|---|
| Recall: Full BidGrid ≥ 26 of 36 real FLAG rows | 0 of 0 | not met |
| Margin over LLM only ≥ 4 rows | +0 | not met |
| Margin over Rules only ≥ 4 rows | +0 | not met |
| Synthetic controls: ≤ 1 of 12 fail | 0 of 12 | met |
| Real controls: ≤ 2 of 12 fail | 0 of 12 | met |

**Pass bar not met.** (Not all three conditions have scored real runs yet.)

The bar rests on 0 rows. Wilson 95% intervals: Full –, LLM only –, Rules –.

### Caltrans vs out-of-state

0 of the 0 real FLAG rows are out of state (TxDOT, Ohio DOT, Mississippi DOT, MaineDOT), with no comparables in the DB, since bidgrid.db holds only Caltrans contracts.

| Condition | California FLAG recall | Out-of-state FLAG recall |
|---|---|---|
| full | – | – |
| llm_only | – | – |
| rules | – | – |

### Secondary results (not in the pass bar)

| Condition | All 72 real rows correct | Recall, real FLAG rows with good/thin coverage |
|---|---|---|
| full | – | – |
| llm_only | – | – |
| rules | – | – |

## 3. Breakdowns (real rows unless noted; accuracy = correct by majority vote, all expected actions)

### By clarity (synthetic only)

| clarity | full | llm_only | rules |
|---|---|---|---|
| specific | – | – | 32/61 (52%) |
| vague | – | – | 3/5 (60%) |

## 4. Run-to-run variation

| Condition | Split | Rows split 2–1 or 1–2 | Correct runs, min–max across run 1/2/3 |
|---|---|---|---|
| rules | synthetic | 0 of 66 | 35–35 of 66 |

## 5. Real FLAG rows Full BidGrid missed

None, or no Full BidGrid real run yet.

## 6. Off-target flags on real rows

0 off-target flags on real FLAG/PARTIAL/INFORM rows ({}). Not counted as false alarms; listed in `results/offtarget_flags_real.csv` for hand review.

## 7. Bugs fixed after the freeze

None.

## Sonnet spot-check (not in the pass bar)

Not run.

## Spend

No paid runs logged yet.

## Cost and time

| Run | Records | Cost | Mean seconds |
|---|---|---|---|
| `2026-12-02_detect_rules_synthetic` | 198 | $0.00 | 0.0 |
