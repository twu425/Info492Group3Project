# BidGrid — GTM Claims Table

INFO 492 | Team 3

The following wording is proposed for the launch materials and is limited to the team's reported evaluation results. The placement column identifies intended placements, not independently verified appearances in the launch video or page.

| Claim, worded exactly as proposed | Where it appears | Supporting experiment | Sample size | What it does not cover |
| --- | --- | --- | --- | --- |
| Catch Up To 66% of problematic bid descriptions that result in pre-bid RFIs. | Landing page main title | Final Analysis Presentation, slide 13: final test results | 36 problematic bid descriptions | Due to the relatively small sample size of 36 problematic bid descriptions, we cannot be sure these cases generalize well all construction projects, which is why we soften our claim by saying "up to 66%". It also does not directly address pre-Bid RFI's, but instead the contexts that result in them, so we claim it catches bid-descriptions that result in RFI's instead of RFI's themselves. |
| An estimation agent identifies more relevant work types, more accurate work types, and delivers more reliable pricing than manual searching alone. Applies to the 4 sub-claims below: | --- | --- | --- | Possibly limited generalizability, as it's based on an evaluation done with a limited sample size as stated on the bottom of the infobox. |
| More effective than a keyword search - Total estimate error of our tool was 48%, compared to 140% of a keyword-search baseline (Summarized from infobox). | Landing page statistics box | Demo 3 pricing evaluation, as reported in the project portfolio | 15 contracts | ^ |
| More effective than a keyword search - Scope coverage of our tool was 98%, compared to 88% of a keyword-search baseline (Summarized from infobox). | Landing page statistics box | Demo 3 pricing evaluation, as reported in the project portfolio | 15 contracts | ^ |
| More effective than a keyword search - Scope coverage of our tool was 73%, compared to 57% of a keyword-search baseline (Summarized from infobox). | Landing page statistics box | Demo 3 pricing evaluation, as reported in the project portfolio | 15 contracts | ^ |
| More effective than a keyword search - Total item price error of our tool was 46.5%, compared to 61.5% of a keyword-search baseline. (Summarized from infobox). | Landing page statistics box | Demo 3 pricing evaluation, as reported in the project portfolio | 15 contracts | ^ |

| In the same test, BidGrid identified twice as many documented issues as the rules-only baseline (24 versus 12). | Landing page — evaluation | Final Analysis Presentation, slide 13: full system versus rules-only baseline | 36 documented issues, evaluated by each method | Does not establish superiority over other rule systems, precision, time savings, or performance on other projects. |
| BidGrid matched the LLM-only baseline in the number of issues identified (24 of 36). | Landing page — evaluation | Final Analysis Presentation, slide 13: full system versus LLM-only baseline | 36 documented issues, evaluated by each method | Does not establish identical flagged issues or better detection performance than the standalone model. |
| In our final case study, each BidGrid flag included its sources for review. | Landing page — review workflow; demo video — flag review, if shown | Final Analysis Presentation, slide 13: source attribution for flags | Final case study; 36 documented issues in the detection evaluation; total number of generated flags not reported here | Source attribution does not guarantee that a flag is correct or that all relevant evidence was retrieved. |
| BidGrid still requires human review: six of nine corrected schedules were flagged in our final test. | Landing page — limitations | Final Analysis Presentation, slide 13: corrected schedule evaluation | 9 corrected schedules | Does not establish the false-positive rate across all document types or live projects. |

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
