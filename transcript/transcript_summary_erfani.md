# Interview Summary: Dr. Mazi Erfani

**Interviewee:** Dr. Mazi Erfani, Construction Management, University of Washington
**Date:** ~October 29, 2026 (date mentioned in the conversation)
**Topic:** Feedback on our bid-data tool for state DOT highway projects (starting with Caltrans, then WSDOT)

---

## Context

We explained that our capstone looks at civil engineering bidding, starting with Caltrans. We showed a demo (built on mock data) plus a new pipeline that pulls Caltrans bid PDFs, parses them and stores the results in a database. One thing we'd noticed: on million-dollar projects, the gap between the 1st- and 7th-place bids is often tiny.

## Dr. Erfani's Research Background

His group works with bid data from three angles:

1. **Price prediction:** using historical bids to predict a good price under new market conditions.
2. **Collusion / anomaly detection:** contractors who compete in the same area know their competitors and sometimes coordinate bids. There have been cases where states sued firms for inflating prices together. His group studies how AI can flag unusual bid patterns.
3. **Price adjustment clauses:** a national, publicly funded project (about $500K) studying how agencies can design contracts that protect the public when prices change after award (see below).

## Feedback on the Data Pipeline

- **Don't scrape PDFs if you can avoid it.** DOT bid data is available in clean CSV form elsewhere.
- **BidX** collects bid data from DOTs nationwide and lets you export CSVs by agency, date and project, with a well-organized item history going back years (he pulled 2017 California data as an example). His group uses it for research.
- BidX was run by one person for a long time and was mostly a data-collection business. **Infotech** later bought it and added paid analytics tiers (about $100 basic and $400 advanced, as he described them). He doesn't know what analysis they actually give you.
- His view of Infotech, based on what friends who work there have told him: it's big but builds little itself. It often buys other companies' products and puts its name on them. That could make it a possible buyer for a product like ours.

## Demo We Showed

- Project view: all bidders on a project, the low bid, and how far below the other bids it came in (e.g., 42% below the highest)
- Item-level price history (e.g., fiber rolls over several quarters)
- Competitor profiles (e.g., what Granite bids on, its win rate, the regions it targets and wins, bids per quarter, and how its item prices compare)
- Head-to-head comparisons between companies
- Planned: an **agentic assistant** that takes a new project (e.g., a half-mile sidewalk in San Francisco), finds similar past projects and line items nearby, and helps draft the item list and prices

He confirmed that inflating mobilization to get paid up front is a known practice called **unbalanced bidding**. Steve Muench had raised the same point.

## Market and Adoption Feedback

- **The value question:** "Does this give me an advantage on my next bid?" If contractors can see that it does, they'll be interested.
- **Trust is the biggest barrier.** Contractors are skeptical of "another AI tool." If you can earn their trust, a subscription around $100/month is trivial next to what they spend on operations.
- **Construction adopts new things slowly.** Firms change only when they clearly feel something is missing.
- **Talk to direct users.** Email construction companies (the bid data already gives you their names), send them a demo, and see who replies. Ask directly whether they'd pay something like $100/month. Offer a free trial and don't price high.
- **Target small contractors.** Large firms already have the resources and portfolio-level intelligence. Small firms don't, and they probably just download data into Excel and summarize it by hand.
- **Public agencies are a second market.** DOTs and local agencies make engineer's estimates and would benefit, but they'd pay little. This matches Steve Muench's SR 520 bridge example, where the engineer's estimate was far below the low bid.
- **A future idea:** an agent that prices the items, assembles the full bid, and leaves one person to review and approve it. Contractors might like it, but trust is uncertain.

Our side: a small Bay Area GC told us they're trying to build something like this internally but haven't had time. BidX costs about $300/month and is basically a spreadsheet. The risk is that the data is all public, so there's little to stop others from copying the idea.

## Price Adjustment and Escalation Insights

- On design-bid-build projects, contractors price today for materials (e.g., asphalt) they may not buy for 2–3 years, so they pad prices to cover expected increases.
- Agencies offer **price adjustment clauses** after award, tied to changes in fuel, asphalt, steel and similar materials.
- His project: collect what bidders priced at bid time, track prices over time, and use indexes to predict prices about 5–6 months ahead, because there's a lag. He named the **National Highway Construction Cost Index (NHCCI)** and a fuel price index. The predictions are combined with project characteristics (size, tonnage of asphalt, steel) to help agencies design better adjustment clauses.
- The key question is whether you can predict prices about 5 months out. If you can, you can protect the agency's interest.
- **Location matters a lot.** For example, WSDOT and Michigan DOT have very different construction costs. **Project size** matters too, since a 1% change on a $500M project is huge.
- **How contractors use adjustments:** large firms buy materials when prices are low, store them, and still collect the adjustment later. They also move materials between projects in their portfolio (e.g., from Seattle to Montana). That's partly how they make money on 5–10% markups.
- **Product idea:** use historical data to show contractors how much they could have gained from price adjustments under different bidding choices.

## Commercialization and Research

- University research is publicly funded for public benefit, so it isn't for profit. Commercializing university work requires going through the university, which takes a share.
- He has no tools on the market himself. He thinks now is a hot time for agentic systems, and that we're free to sell ours as students.

## Other Resources

- **AEC+Tech:** a company (and conference) whose founder connects contractors with tech solutions for needs like bidding, planning and design. Searching for bidding tools there showed many AI pre-construction and bidding products, but he isn't sure how good they are. One example (name unclear in the transcript, possibly "Level Bid") appeared to list DPR as a client.
- He also saw a "pricing intelligence for highway contracts" competitor we showed him (name unclear in the transcript) and wasn't sure how many customers it has.

## Next Steps

- [ ] Switch the data source from PDF scraping to BidX / Infotech CSV exports
- [ ] Reach out to small California contractors with a demo, gauge interest at about $100/month (or lower), and offer a free trial
- [ ] Explore public agencies (DOTs, local agencies) for engineer's estimate support
- [ ] Consider adding price escalation and price adjustment analysis (NHCCI, fuel index)
- [ ] Browse AEC+Tech's listings to map competing bidding tools
- [ ] Look through other UW Construction Management faculty for more contacts (he didn't have specific names)
