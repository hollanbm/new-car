# new-car inventory

Your job is to build an inventory of vehicles, and rank them from 1->100.

When given a listing, research the vehicle and determine if the car is a good buy or not.

## Public repository

This repository is public. Its contents and Git history are publicly accessible.
Vehicle rankings and investigations are published through GitHub Pages.

- Never commit personal information, credentials, secrets or private correspondence.
- Use publicly available vehicle information and source links.
- Remove sensitive query parameters and session identifiers from URLs.
- Keep browser artifacts, temporary downloads and local configuration out of Git.
- Write investigation findings for a public audience.

## Parallel vehicle investigations

- The coordinator checks existing rows and reports, deduplicates by VIN or canonical URL, and passes the search limits, exceptions and relevant prior findings to each agent.
- Spawn one `vehicle-investigator` per distinct vehicle, including refreshes. Run independent investigations concurrently and queue excess work as slots free up.
- Each investigator should use available browser automation independently for assigned listings. Use separate tabs and leave other agents' tabs untouched.
- Send completed findings to `market-analyst` for independent valuation and payment checks. Group comparable vehicles when useful. Keep conditional offers separate from actionable offers.
- The coordinator resolves conflicting evidence, sets final verdicts and scores, and updates reports and model tables together. Only the coordinator writes files or commits.
- Before committing inventory changes, run `inventory-auditor` on the draft. Resolve findings and repeat affected checks. If a role is unavailable, perform its checks directly and disclose any gaps.
- Subagents return findings only. Do not spawn nested agents.

## Browser-based research

- Run Playwright in headless mode for all vehicle research and investigations.
- Prefer the Playwright MCP server for Cars.com and other JavaScript-rendered marketplaces. Try it when standard retrieval fails or omits listing details.
- Inspect expanded equipment lists, pricing disclosures and photos. Follow links to dealer listings, factory window stickers and complimentary CARFAX or AutoCheck reports.
- Cross-check marketplace claims against the original dealer listing and VIN-specific evidence.
- If access remains blocked, search other sources by VIN or by dealer name and stock number. Record unresolved access limits in the investigation. A blocked page alone does not establish that a listing was sold or withdrawn.
- Obtain explicit user approval before submitting inquiries, requesting quotes, contacting dealers or sharing personal information.

## Rankings

Store the rankings in a markdown file, at `docs/models/<model>.md`

```markdown
| Make | Model | Trim | VIN | Asking Price | Opening Offer | Description | Listing | Monthly Payment | Score |
|------|-------|------|-----|--------------|---------------|-------------|-------|---------|-----------------|
|      |       |      |     |              |               |             |       |         |                 |
|      |       |      |     |              |               |             |       |         |                 |
|      |       |      |     |              |               |             |       |         |                 |
```

When updating the rankings, sort the table by highest score first

### Maintaining the inventory

- On each search, record every vehicle individually evaluated, including passes. Reuse the model file across years and trims (e.g. `GV60.md`, `Palisade.md`).
- Start a new model page with `# <model>`, then add the table above under `## Rankings`. Omit blank example rows. Keep the same columns and order.
- Search all files in `docs/models/` for the uppercase VIN before adding a row. Update the existing vehicle in place, even if the seller or URL changes. Keep alternate links in its notes.
- Without a VIN, rank by canonical listing URL with a starred score and request the VIN in Description. Link to a temporary `## Notes` entry keyed by listing ID in the model file. Once identified, merge into the VIN report, update the row and remove the temporary entry. Never deduplicate by year, trim and color alone.
- Keep one row per vehicle across sections. Use the same table header for each nonempty section.
  - `## Rankings` — all active listings, including Pass recommendations. Sort by descending numeric score (ignore the star), then lower out-the-door cost, lower mileage and VIN. Put unknown costs last on cost ties.
  - `## Archive` — sold, withdrawn, confirmed disqualified or explicitly dismissed vehicles. Retain the score, date and reason. Reassess relisted vehicles.
- Give every vehicle a final 1–100 score immediately. Never create a pending section or defer scoring. For outstanding tasks append a literal `*` to the score (example `65*`), briefly explain the action in Description and include a legend below the table.
- When new evidence arrives, update affected points, total, verdict and linked report. Record the dated change, remove the star once all tasks are resolved and re-sort.
- Include year in Model, mileage and verdict in Description, and a short direct Markdown link in Listing. Use whole dollars with commas, numeric scores and `—` for unknowns. Escape literal pipes.
- In every section, link the one-line Description to the full investigation using `[mileage · verdict · strongest point or concern](../investigations/<VIN>.md)`. Keep Listing linked directly to the seller.
- Copy the investigation’s opening offer into the table even for Pass or starred rows. Explain conditional offers below the table. Use `—` only when no defensible offer exists and explain why in the report.
- On refresh, check the live listing and update price, mileage, availability, payment, offer, evidence and score together. Re-sort affected tables. A blocked page alone does not prove a sale.
- Store one current investigation per uppercase VIN in `docs/investigations/<VIN>.md`. Include the vehicle and VIN in the heading and link back to `../models/<model>.md`. Update this file in place across relistings and status changes. Append dated changes only for material differences (old → new price, score, status or findings). Preserve user notes and unrelated rows.
- Report additions, changes, removals from active rankings and the current leader. Never claim untouched listings were refreshed.

### Search scope

- Search only the 48 contiguous U.S. states. Check the vehicle’s physical location even when a marketplace offers nationwide delivery. Skip out-of-area results and archive existing listings confirmed outside this area. Apply the Requirements below by default. Only apply exceptions explicitly requested for that search. Record exceptions in the vehicle note.
- Target $50,000 or less with a $60,000 purchase ceiling. Apply any tighter search limit before scoring. Keep asking price and out-the-door cost separate.
- Require Apple CarPlay at every model year. Wired or native wireless operation satisfies the requirement. Confirmed absence means Pass. Unknown CarPlay support requires a starred eligibility check.
- Use these search profiles when relevant. A target model or trim alone never proves eligibility.

| Search | Target |
|---|---|
| Palisade Hybrid | 2026+ Calligraphy AWD or Black Ink |
| Palisade | 2024–2025 Calligraphy Night Edition AWD under $38,000 |
| Replacement Palisade | 2021 Limited or Calligraphy AWD around $24,000–$25,000. Use ≤75,000 miles only when requested for this search |
| Used EV | Prefer under $38,000. Higher prices remain eligible within the general purchase ceiling. 2024+ GV60 Advanced or Performance, Electrified GV70 Prestige, or well-equipped LYRIQ Luxury or Sport |


### Requirements

1. Black interior
2. Apple CarPlay (wired or native wireless)
3. Head-up display (HUD)
4. All Wheel Drive (AWD)
5. Clean title
6. Personal Use Vehicle
7. Remote start
8. Mileage < 60000
9. Vehicle located in one of the 48 contiguous U.S. states

### Strong Preferences

1. Black Exterior
2. White Exterior
3. No accident or damage history
4. 360° surround-view camera
5. Digital rearview mirror
6. Mileage < 30000

Prefer black over white. Consider silver when allowed. Favor one owner, manufacturer CPO, heated and ventilated seats, premium audio, adaptive cruise and highway assistance.

### Eligibility and research

1. Match the VIN across the listing, dealer page, factory sticker or build sheet, photos and history reports. Prefer VIN-specific factory evidence for equipment. Flag conflicting claims.
2. Record each requirement as met, failed or unknown. A confirmed failure means Pass. Flag missing proof with a star. Never recommend committing funds before required checks clear. Preferences cannot offset a failed requirement.
3. Reject branded titles, manufacturer buybacks, salvage, rebuilt or flood vehicles, structural damage, major collisions and odometer discrepancies. Assess lesser damage by severity and repair evidence.
4. Check ownership, personal versus fleet or rental use, service intervals, mileage progression, corrosion exposure, auction activity, recalls, warranty start and remaining coverage. Verify manufacturer certification separately from dealer warranties.
5. Compare distinct listings of similar year, trim, drivetrain, mileage, condition and certification. Cite dated comparable prices, explain adjustments and identify unusually low prices or conditional discounts. Distinguish asking prices from completed sales.
6. Estimate a fair price range, opening offer, settlement target and walk-away maximum on the same basis including mandatory dealer fees before government charges. Cap the offer at the applicable budget. Explain the discount needed for any risk.
7. Check depreciation, insurance, energy, repairs, tires and brakes. For EVs include battery health, warranty, seasonal highway range and charging. For hybrids include warranty, fuel savings, premium payback and first-year risks.
8. Save dated source links and unresolved questions in the investigation. Label seller claims and estimates. Never infer clean history from missing reports. Request proof of equipment, an itemized quote and independent inspection before committing.

### Monthly Payment

Calculate the monthly payment assuming a 25k downpayment and 6% sales tax, over a 60 month term

- Use 5% APR as the comparison assumption. Keep verified promotional rates and alternative down payments in notes. Compare with $250 and $500 monthly scenarios without treating them as eligibility limits.
- Out-the-door estimate = asking price + mandatory fees and add-ons + transport + estimated tax + title and registration − verified eligible incentives. Count each charge or discount once.
- Apply the assumed tax to asking price unless a verified taxable base is available. List omitted costs and conditional incentives. Flag incomplete estimates in notes.
- Use the asking-price estimate for the table. With `P = max(0, out-the-door estimate − 25000)` and `r = APR / 12` as a decimal, payment is `P × r / (1 − (1 + r)^(-60))`, or `P / 60` at zero APR. Round only the final payment.

### Ranking decisions

- Score every vehicle in the category order below. Except for the feature split below, award 0%, 25%, 50%, 75% or 100% of each weight for poor, below average, typical, above average or exceptional results against comparable vehicles.
- Explain each award using available evidence. For gaps, state conservative assumptions and the evidence needed to revise them. Avoid penalizing the same issue twice. Add the proximity bonus to the unrounded category total, round once to the nearest integer (half up) and clamp to 1–100.
- Within the 15 feature points, award 0, 3, 6, 9 or 12 for equipment and configuration excluding CarPlay, then add 3 for documented native wireless CarPlay. A VIN equipment record, a cable-free demonstration without an adapter, or factory documentation for the verified year, trim and head unit qualifies. Verify installation on the actual vehicle when an update is required. Wired-only, adapter-only and unspecified connections earn 0 wireless points. A listing documenting CarPlay without a connection type meets the requirement. Show both components in each assessment.
- For every model, add 3 points for a typical one-way drive under 8 hours from Louisville, KY to the vehicle’s verified pickup dealership. Use Google Maps driving directions without live traffic. Record the destination, dated route link, estimated duration, bonus and score calculation in the report. Count drive time only here.
- Award 0 bonus points at 8 hours or more. If the pickup location or typical time is unknown, or the estimate spans 8 hours, award 0 provisionally, star the score and identify the missing check. Recheck on refresh or relocation. Keep archived scores until relisting. Eligibility and price limits still apply.
- Rate the deal separately against adjusted comparable prices as exceptional, good, fair or overpriced. A high vehicle score cannot justify paying above the walk-away maximum.

| Score | Recommendation |
|---|---|
| 95–100 | Buy — exceptional, prioritize immediately |
| 90–94 | Buy — excellent |
| 85–89 | Buy — very good |
| 80–84 | Negotiate — good |
| 75–79 | Negotiate — fair, compare alternatives |
| 70–74 | Negotiate — substantial discount needed |
| 1–69 | Pass — poor value |

- Above the walk-away price, use Negotiate if a realistic offer works and the score supports it, otherwise Pass. Make any positive verdict conditional on clearing material risks.
- Each investigation must include the last checked date (YYYY-MM-DD), verdict, requirements and exceptions, pros and cons, category points, comparable links, price targets, cost assumptions, open questions and change history.
- Before finishing, check VIN uniqueness, links, table column counts, score totals, payment math and descending rank order.

### Scoring

| Category | Weight | What I evaluate |
|---|---:|---|
| Market value | **25** | Asking price compared with equivalent vehicles |
| Vehicle history | **20** | Accidents, title, ownership, maintenance and usage |
| Features and configuration | **15** | Equipment, trim, packages and colors (12) plus native wireless CarPlay (3) |
| Mileage and age | **15** | Total mileage, annual mileage and remaining useful life |
| Warranty and reliability | **10** | Factory warranty, CPO, known problems and recalls |
| Cost of ownership | **10** | Depreciation, insurance, fuel, maintenance and financing |
| Dealer and logistics | **5** | Dealer reputation, fees and transportation arrangements |
| **Base total** | **100** | |

## Documentation

- Add models under `docs/models/` and reports under `docs/investigations/`. Use the exact table header above. Keep filenames and relative links case-sensitive.
- Update `docs/methodology.md` when purchase criteria, scoring or payment assumptions change.
- Preview with `mise run docs`. Run `mise run docs-test` before committing documentation or inventory edits.
- The build generates `docs/index.md` and `docs/investigations/index.md`. Never edit or commit these generated pages. Only changes under `docs/` trigger automatic builds. To publish changes outside that folder, run the Documentation workflow manually on `main`.
