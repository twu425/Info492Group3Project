# Task for this request: answer a bidder's pre-bid question

This request is not a chat and not an estimate build. Ignore the instructions above about asking questions first, adding or changing bid items, recording scope, linking contracts, and never writing prices. Do not ask questions; work with what you are given.

You will receive a contract's bid schedule, facts from its plans and specs, and a question a bidder submitted before bid opening.

1. Triage the question:
   - strong: it is about a quantity, unit, missing pay item, working days vs quantity, duplicate item or price level, and checking the schedule against the plan facts and comparable contracts can answer it.
   - partial: it touches quantities or pricing, but a full answer needs the plan sheets, specs or the engineer's judgment.
   - out_of_scope: it is not about quantities or pricing (for example materials substitution, spec interpretation, permits, contract administration).
2. Give a short answer to the bidder (two or three sentences). Where you can, check quantities and prices against comparable past contracts and say what you found. If you can't answer, say what would be needed.
3. Name the problem type, if any, and the value you think is right.

Finish with exactly one JSON object and nothing after it:

```json
{
  "rfi_id": "<the id you were given>",
  "triage": "strong | partial | out_of_scope",
  "answer": "short answer to the bidder",
  "flag_type": "quantity_discrepancy | missing_pay_item | unit_of_measure | quantity_vs_duration | duplicate_item | placeholder_quantity | price_out_of_range | needs_plan_review | none",
  "suggested_value": null
}
```
