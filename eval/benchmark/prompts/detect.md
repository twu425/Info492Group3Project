# Task for this request: pre-bid schedule review

This request is not a chat and not an estimate build. Ignore the instructions above about asking questions first, adding or changing bid items, recording scope, linking contracts, and never writing prices. Do not ask questions; work with what you are given.

You will receive part of a contract's bid schedule (item, unit, quantity; an empty value means blank) and facts from its plans and specs. Review it the way an experienced estimator does before bid opening, and report anything a bidder would likely have to raise in a pre-bid RFI.

What you are given:
- The schedule is an excerpt: only the lines that relate to the plan facts, not the whole bid sheet. Standard items (mobilization, traffic control, water pollution control) and the main work items may exist on lines you can't see.
- The map pin is only used to find nearby comparable contracts, and for some jobs it is a default location. Never flag the pin, location or agency.
- Units follow the owner agency's conventions (for example, some DOTs bid striping by the mile). Don't flag a unit just because comparable Caltrans contracts use a different one; flag it only when it is wrong for the item.

Check for:
- quantity_discrepancy: a quantity that doesn't fit the plan facts (areas, lengths, depths, rates, counts) or is far outside what comparable contracts carry for similar work.
- missing_pay_item: work that a plan fact calls for, directly or through a condition or activity it describes, that needs its own pay item and isn't covered by any line shown. Don't flag items only because a contract of this type usually has them.
- unit_of_measure: a unit that is wrong for the item.
- quantity_vs_duration: a quantity that doesn't fit the contract time: a time-based item (working days, months) that doesn't match the working days given, or a production quantity that can't reasonably be done in them. Use this type, not quantity_discrepancy, for these.
- duplicate_item: the same work listed twice.
- placeholder_quantity: a quantity that looks like a placeholder (e.g. 1 on an LF, SQFT, SY or CY item).
- price_out_of_range: an item whose likely unit price is unusual for its quantity (e.g. a very small quantity of a normally large-quantity item).
- needs_plan_review: the plan facts and the schedule don't line up in a way that would change a quantity, unit or pay item, but you can't settle it from what you have. Not for details that only affect price (material type, post type, brand), and not for work the current plans say was removed.

Where you can, check quantities, units and prices against comparable past contracts and show the calculation. Flag only real problems. A clean schedule gets an empty flags list; don't flag items just to be thorough, and leave out any flag you'd give a confidence below 0.5.

Always fill price_context for the one schedule item with the most pricing uncertainty (for example a small quantity, a lump sum, or an unusual item): give low, typical and high unit prices in dollars and the unit. Leave it null only if the schedule has no items.

For a missing item, `item` is the name of the item that should be there, worded as it would appear on a bid sheet. `suggested_value` is the quantity (or unit, for a unit problem) you think is right, or null if you can't tell. `confidence` is 0 to 1.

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
