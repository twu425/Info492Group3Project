# BidGrid — GTM Claims Table

INFO 492 | Team 3

The following wording is proposed for the launch materials and is limited to the team's reported evaluation results. The placement column identifies intended placements, not independently verified appearances in the launch video or page.

| Claim, worded exactly as proposed | Where it appears (proposed) | Supporting experiment | Sample size | What it does not cover |
| --- | --- | --- | --- | --- |
| In our final RFI case study, BidGrid identified 24 of 36 documented issues. | Landing page — evaluation; demo video — results, if shown | Final Analysis Presentation, slide 13: final test results | 36 documented issues | This is a case-specific detection count, not overall accuracy or performance on live projects. Twelve issues were not detected. The target of 26 was not met. |
| In the same test, BidGrid identified twice as many documented issues as the rules-only baseline (24 versus 12). | Landing page — evaluation | Final Analysis Presentation, slide 13: full system versus rules-only baseline | 36 documented issues, evaluated by each method | Does not establish superiority over other rule systems, precision, time savings, or performance on other projects. |
| BidGrid matched the LLM-only baseline in the number of issues identified (24 of 36). | Landing page — evaluation | Final Analysis Presentation, slide 13: full system versus LLM-only baseline | 36 documented issues, evaluated by each method | Does not establish identical flagged issues or better detection performance than the standalone model. |
| In our final case study, each BidGrid flag included its sources for review. | Landing page — review workflow; demo video — flag review, if shown | Final Analysis Presentation, slide 13: source attribution for flags | Final case study; 36 documented issues in the detection evaluation; total number of generated flags not reported here | Source attribution does not guarantee that a flag is correct or that all relevant evidence was retrieved. |
| BidGrid still requires human review: six of nine corrected schedules were flagged in our final test. | Landing page — limitations | Final Analysis Presentation, slide 13: corrected schedule evaluation | 9 corrected schedules | Does not establish the false-positive rate across all document types or live projects. |
| In an earlier evaluation on 15 contracts, total estimate error of our tool was 48%, compared to 140% of a keyword-search baseline. | Landing page — pricing evaluation, if included | Demo 3 pricing evaluation, as reported in the project portfolio | 15 contracts | Limited historical evaluation; does not guarantee future estimate accuracy. Error metric and baseline should be checked against the original Demo 3 results before publication. |
| In that 15-contract evaluation, our tool had an item price error 46.5%, compared to 61.5% item price error of a key-word search baseline. | Landing page — pricing evaluation, if included | Demo 3 pricing evaluation, as reported in the project portfolio | 15 contracts; item-level count not established here | Does not establish generalization to unseen projects or all item types. Error metric and baseline should be checked against the original Demo 3 results before publication. |

## Claims excluded from the launch

- Guaranteed estimate accuracy or error-free RFI review.
- Measured time or cost savings for estimators.
- Better detection than the standalone LLM.
- Readiness for autonomous use on live projects or full bid packages.

The available evaluations do not support these statements. BidGrid is a decision-support prototype, not a replacement for professional judgment.

## Evidence references

- Final Analysis Presentation, slide 13 (Final Test Results — Real Flag Rows).
- Demo 3 pricing evaluation (reported in the project portfolio, BidGrid / Evaluation).
- [Project repository](https://github.com/twu425/Info492Group3Project).

Before release, match the wording and placement against the actual landing page and video, remove any unused rows, add any additional supported claims, and link the exact evaluation artifacts in the repository. The hosted launch materials and video have not been independently verified here.
