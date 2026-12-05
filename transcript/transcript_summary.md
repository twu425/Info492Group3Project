CONVERSATION SUMMARY
Informational interview with Steve Muench (University of Washington, Construction Management) about public-works bidding and a bid-data analysis tool

------------------------------------------------------------
CONTEXT
------------------------------------------------------------
A student (engineering background, not construction management) followed up on Professor Muench's feedback on a tool he and his team are building. The tool aggregates public unit bid price data (e.g., Caltrans, WSDOT) and lets users query it in plain English. He asked how bidding works in practice and whether contractors would find the tool useful.

------------------------------------------------------------
1. HOW PUBLIC PROJECT BIDDING WORKS
------------------------------------------------------------
Private owners can run procurement however they want. Public projects usually use one of two contract types:

- Competitively bid: The owner advertises the project, qualified contractors submit sealed bids, and the lowest responsible bidder wins. It's seen as fair and transparent, so it dominates public work.
- Negotiated: The owner negotiates scope and price with a few contractors. It's less formal and seen as less transparent, so it's rarer in public work.

Pricing methods:
- Stipulated sum / fixed price: One total price. How the contractor splits it up internally doesn't matter to the owner.
- Unit price (a version of fixed price): Common at DOTs, cities and counties. The owner defines standard work items and estimates the quantity of each. The contractor bids a unit price per item, multiplies it by the owner's quantity, and adds up the items to get the total bid.
  - Why use it: If actual quantities differ (especially earthwork, which is hard to estimate precisely), the owner pays the same unit price for the actual quantity without redoing the contract.
  - Usually there's a limit (about 20-25% change in quantity). Beyond that, the contract item gets renegotiated.
- Cost plus fee: The contractor charges actual costs plus a fee for overhead and profit (like a home kitchen remodel). Less common for public work.

WSDOT mostly uses competitively bid, fixed-price contracts with unit prices, and tracks unit prices over time against a standard list of items. Its public "Unit Bid Analysis" tool dates to roughly the 1990s. It has little context and you can't sort, group or ask it questions in plain language.

------------------------------------------------------------
2. THE CONTRACTOR'S SIDE
------------------------------------------------------------
- Contractors build estimates from their own detailed internal cost data: labor hours, crew size, wages, benefits, overhead, equipment and depreciation, material sourcing and haul distances.
- That data is proprietary and often is their competitive advantage (a faster or cheaper method wins bids).
- Big national contractors use sophisticated estimating databases. Small firms (often 1-4 people) may just use spreadsheets.
- How long an estimate takes depends on the job. For routine work (e.g., a trench they've dug 50 times), they pull up past assemblies and adjust for site conditions. New or unfamiliar work carries more risk and variability.
- Contractors rarely look at public unit bid tools because they know their own costs much more precisely.
- Close finishes (e.g., an $8K gap on a $5M Caltrans job) are normal. Contractors generally know where they were high or low and why.

------------------------------------------------------------
3. WHY BID LINE ITEMS CAN BE MISLEADING
------------------------------------------------------------
- Unit prices in a bid don't necessarily reflect true costs. Contractors can shift money between items on purpose.
- Mobilization is the classic example. It's supposed to cover getting crews and equipment set up, but really it's the first item a contractor can bill. Contractors load as much as they can into it to reduce how much of the project they have to finance, since they're paid monthly or every two months, after the work is done.
- Owners often cap mobilization at a percentage of the total bid to stop abuse.
- So "Company A always bids low on mobilization" doesn't necessarily mean Company A has lower costs.

------------------------------------------------------------
4. THE PROFESSOR'S VIEW OF THE TOOL'S MARKET
------------------------------------------------------------
Strongest fit: Owners and design firms (engineer's estimates)
- Owners need cost estimates early to secure funding and budget. Design consultants usually produce the engineer's estimate.
- They don't have contractors' cost data, only public unit bid prices, and they often average those crudely (e.g., "last 30 jobs in this region").
- They often miss things like quantity effects (small quantities cost more per unit; large quantities get bulk pricing), location and job type.
- The tool can break this down by location, company, region and type, and users can just ask instead of needing "19 button clicks."
- Getting the estimate wrong is costly. Example: the SR 520 bridge work near UW was estimated at about $800M, and the low bid came in at about $1.4B, forcing WSDOT to check whether it had enough funding.
- WSDOT is reportedly concerned about the accuracy of its estimates and is pursuing research to improve them.

Secondary fit: Contractors, for strategy rather than individual bids
- Contractors usually already know whether they're competitive on a given bid, and may bid anyway (e.g., to keep staff busy or train them). Bidding costs time and money, and they need a certain hit rate.
- Where it could help: market-level decisions, such as whether to expand into a region (e.g., Northern California) based on bid volume and price trends across the state.

------------------------------------------------------------
5. STATE OF INDUSTRY SOFTWARE
------------------------------------------------------------
- The construction industry generally isn't very tech-savvy, though some firms are.
- Much of the core software is decades old. The estimating software the professor teaches is essentially a Microsoft Access-style program built about 25 years ago and now run in a cloud Windows environment ("a Model T driving around in the modern world").
- Scheduling: Oracle Primavera P6 is the ~30-year-old industry standard. Planera is a newer, web-based, more intuitive alternative he's teaching for the first time. It has little market share so far.
- Many incumbents are "yesterday's computing plus an AI assistant slapped on."
- Not having a construction background can be an advantage because you think about the problem with fresh eyes.

------------------------------------------------------------
6. COMPETITIVE LANDSCAPE (STUDENT'S OBSERVATION)
------------------------------------------------------------
The student noted a few existing companies doing something similar that seem to target contractors. To him they look like "a giant spreadsheet," but they appear to be growing and hiring.

------------------------------------------------------------
CONTACTS / NEXT STEPS
------------------------------------------------------------
- Mazi Erfani (UW colleague of Prof. Muench, down the hall): Working on a proposal to use AI to help WSDOT improve its estimates. The student has already emailed him. He's been out of town.
- Julian Yamamura (UW teaching professor; name spelling in transcript is uncertain): Former heavy civil contractor. Teaches estimating and scheduling. Could offer practical insights.
- Consider positioning the tool primarily for owners and design consultants (engineer's estimates), with contractor market analysis as a secondary use case.