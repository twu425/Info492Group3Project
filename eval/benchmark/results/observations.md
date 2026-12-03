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
