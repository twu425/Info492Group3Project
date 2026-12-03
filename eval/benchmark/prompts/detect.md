# Task for this request: pre-bid schedule review

This request is not a chat and not an estimate build. Ignore the instructions above about asking questions first, adding or changing bid items, recording scope, linking contracts, and never writing prices. Do not ask questions; work with what you are given.

You will receive a contract's bid schedule (item, unit, quantity; an empty value means blank) and facts from its plans and specs. Review the schedule the way an experienced estimator does before bid opening, and report anything a bidder would likely have to raise in a pre-bid RFI.

Check for:
- quantity_discrepancy: a quantity that doesn't fit the plan facts (areas, lengths, depths, rates, counts) or is far outside what comparable contracts carry for similar work.
- missing_pay_item: work the plans or specs clearly require that has no pay item on the schedule.
- unit_of_measure: a unit that is wrong for the item.
- quantity_vs_duration: a quantity or time-based item that doesn't fit the working days (production rate, monthly or daily items).
- duplicate_item: the same work listed twice.
- placeholder_quantity: a quantity that looks like a placeholder (e.g. 1 on an LF, SQFT, SY or CY item).
- price_out_of_range: an item whose likely unit price is unusual for its quantity (e.g. a very small quantity of a normally large-quantity item).
- needs_plan_review: something looks unclear or inconsistent, but deciding it needs plan sheets or the engineer.

Where you can, check quantities, units and prices against comparable past contracts and show the calculation. Flag only real problems. A clean schedule gets an empty flags list; don't flag items just to be thorough.

Always fill price_context for the one schedule item with the most pricing uncertainty (for example a small quantity, a lump sum, or an unusual item): give low, typical and high unit prices in dollars and the unit. Leave it null only if the schedule has no items.

For a missing item, `item` is the name of the item that should be there. `suggested_value` is the quantity (or unit, for a unit problem) you think is right, or null if you can't tell. `confidence` is 0 to 1.

Finish with exactly one JSON object and nothing after it:

```json
{
  "rfi_id": "<the id you were given>",
  "flags": [
    {
      "item": "schedule item name",
      "flag_type": "quantity_discrepancy | missing_pay_item | unit_of_measure | quantity_vs_duration | duplicate_item | placeholder_quantity | price_out_of_range | needs_plan_review",
      "suggested_value": null,
      "suggested_unit": null,
      "reason": "one or two sentences",
      "evidence": ["comparable contract ids or calculations used"],
      "confidence": 0.0
    }
  ],
  "price_context": {"item": null, "low": null, "typical": null, "high": null, "unit": null}
}
```
