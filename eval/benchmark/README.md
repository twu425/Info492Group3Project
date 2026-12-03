# BidGrid RFI benchmark

Tests whether BidGrid's agent catches the problems in pre-bid RFIs before a bidder has to ask. The full spec is `docs/BENCHMARK_INSTRUCTIONS.md`, and decisions that extend it are logged in `docs/data_issues.md`.

## Layout

```
eval/benchmark/
├── src/       scripts (Python) and runner.ts (calls the BidGrid agent)
├── data/      source CSVs: the 147-row benchmark and the original RFI file (never edited)
├── config/    frozen inputs: target_items.csv, pin_table.json, model, pricing, abbreviations
├── prompts/   task, judge and LLM-only system prompts
├── docs/      the spec and the data-issues / decisions log
├── tests/     unit checks
└── results/   comparable_coverage.csv, report.md, frozen_config.txt; runs/<run_dir>/ per run
```

## Setup

```
python3 -m venv eval/benchmark/.venv
eval/benchmark/.venv/bin/pip install -r eval/benchmark/requirements.txt
```

- Run every command below with that venv's Python (`eval/benchmark/.venv/bin/python`), or activate it first so `python` points to it.
- The LLM conditions call the agent through `src/runner.ts` (`npx tsx`), which reads `ANTHROPIC_API_KEY` from `.env.local`.
- Run everything from the repo root.

## Commands

```
python eval/benchmark/src/build_targets.py     # config/target_items.csv from bid_items (approved, then frozen)
python eval/benchmark/src/coverage.py          # results/comparable_coverage.csv (strict rule; reporting only)
python eval/benchmark/src/pins.py              # config/pin_table.json (map pin per row)

python eval/benchmark/src/run.py --cost-check  # Step 7: 5 synthetic rows x 1 run, full + llm_only, projected total

python eval/benchmark/src/run.py --mode detect --condition full --split synthetic
python eval/benchmark/src/freeze.py            # write results/frozen_config.txt before the first real run
python eval/benchmark/src/run.py --mode detect --condition full --split real
python eval/benchmark/src/run.py --mode detect --condition llm_only --split real
python eval/benchmark/src/run.py --mode detect --condition rules --split real
python eval/benchmark/src/run.py --mode detect --condition full --split real --runs 1 \
    --model claude-sonnet-5-5 --label sonnet_spotcheck --ids R-005 R-008 R-010 R-020 R-045 R-050 R-052 R-059 R-061 R-066
python eval/benchmark/src/score.py eval/benchmark/results/runs/<run_dir>
python eval/benchmark/src/report.py
```

**Setup scripts**
- `build_targets.py`, `coverage.py` and `pins.py` build the fixed inputs (`config/target_items.csv`, `results/comparable_coverage.csv`, `config/pin_table.json`). They're already run, and their outputs are part of the frozen config.

**`run.py`**
- Runs one mode × condition × split, 3 times per row by default, and writes `results/runs/<date>_<mode>_<condition>_<split>/raw.jsonl`.
- **Splits:**
  - `synthetic` is the dev set.
  - `real` is the test set: the real rows, the twins, and in answer mode the 22 out-of-scope RFIs.
  - `all` is both.
- **Freeze guard:** test-set rows only run if `results/frozen_config.txt` exists and still matches (`freeze.py --check`).
- **Options:**
  - `--ids R-007 S-001` or `--limit N` runs a subset.
  - `--label dev1` tags a dev run; `report.py` ignores labeled runs.
  - `--concurrency 4` sets how many agent calls run in parallel.

**`score.py`**
- Writes `scored.csv` (one line per row per run), `summary.csv` (majority vote, mean and 2–1 splits per row) and `offtarget_flags.csv` (off-target flags on real rows) into the run directory.
- Mode B (answer mode, with the LLM judge) is still in the code but was dropped from the benchmark for budget.

**`report.py`**
- Builds `results/report.md` from the newest scored run of each mode, condition and split.
- It also writes `results/offtarget_flags_real.csv`.

**Tests**
- `python -m pytest eval/benchmark/tests -q` runs the unit checks.

## Budget

`run.py` logs every paid run to `results/spend.jsonl` and refuses a run whose projected cost (with a 25% margin) would take the total over $4.

## Conditions

| Condition | What runs |
|---|---|
| `full` | BidGrid's system prompt, read-only tools over `scraper/data/bidgrid.db`, 8-step cap, plus the task prompt in `prompts/` |
| `llm_only` | Same model and task prompt, with `prompts/system_llm_only.md` (tool text removed) and no tools |
| `rules` | `src/rules.py`: the doc's six deterministic checks, with no LLM and no data |

What the agent sees:
- Only the `input_` columns. Synthetic labels are masked.
- An opaque case id, never the row id.
- A map pin from `pins.py`.
