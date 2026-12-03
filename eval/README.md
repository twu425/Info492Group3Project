# Evals

| Folder | What it is |
|---|---|
| `docs/` | Background: `Eval Lab.pdf`, `Eval Table.pdf` |
| `harness/` | Estimate-agent eval: builds bid item lists for fixture contracts (leave-one-out) and answers data questions. Run with `npx tsx eval/harness/run.ts [--label X] [--limit N]` or `npx tsx eval/harness/run-questions.ts [--runs 3]`; results go to `harness/results/`. |
| `benchmark/` | RFI benchmark: does BidGrid catch the problems bidders raise in pre-bid RFIs before they ask? See `benchmark/README.md`. |

Both read `ANTHROPIC_API_KEY` from `.env.local` and run from the repo root.
