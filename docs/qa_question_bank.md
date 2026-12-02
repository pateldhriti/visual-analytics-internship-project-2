# Q&A Question Bank: Final Presentation

Twenty questions the panel is likely to ask, with the team's answers. Each answer fits in about 30 seconds and uses only figures from the final report and the warehouse views. All of them were rechecked against the database on December 1, 2026. The suggested speaker is the member who owns that part, but anyone can answer. If a question needs a chart, open the live dashboard or the fallback PDFs in `dashboard_fallback_pdfs_2026-12-01`.

## The data

**1. Why are the incomes from 2020 when the rents run to 2025?** *(Dhritiben)*
The 2021 Census reports 2020 incomes, and it is the latest source of renter household incomes we can match to shelter costs for Windsor. There is no yearly income source at the city level. So every combined figure says it compares 2020 incomes with 2025 rents, and we read it as an upper bound: incomes have risen since, so the true gap is probably smaller. The 2026 Census will update it.

**2. 2020 was a pandemic year. Doesn't that distort the incomes?** *(Dhritiben)*
Yes, somewhat. Government benefits raised many low incomes in 2020, so the share of renters over the 30% line may be lower than in a typical year. That makes our Story 1 burden figure, 34.8% of renters, conservative rather than exaggerated.

**3. Why only purpose-built rentals?** *(Romit)*
That is what CMHC's Rental Market Survey covers: buildings with three or more rental units. Rented condos, basements and houses (the secondary market) are surveyed separately and less consistently. Our rents and vacancy describe the purpose-built market. Story 1, from the Census, covers every renter.

**4. How do you know your numbers are right?** *(Pavan)*
- **Same as Statistics Canada:** we computed Story 1 ourselves and it matches Statistics Canada's published rates exactly: 34.8% of renters and 10.9% of owners, a difference of zero.
- **Data tests:** 97 tests check that every view runs, shares add to 100%, zones add to the Windsor total, and the same figure is equal in every story.
- **Fresh rebuild:** on December 1, a fresh clone rebuilt the warehouse value for value.

**5. What happens if Statistics Canada or CMHC changes a file?** *(Romit)*
A schema guard compares every one of the 27 source files with its saved structure before anything loads. A renamed, added or removed column stops the run, writes an alert, and leaves the dashboards on the last good data. New years in a header are allowed, so a normal new edition passes.

**6. How is the data kept up to date?** *(Romit)*
A weekly refresh downloads the tables that change, runs the checks, reloads the warehouse and rebuilds the views. That is one command, `scheduled_refresh.py`. Seven files still need saving by hand, because their sites refuse scripted downloads or have moved the files.

**7. What do the CMHC reliability grades and gaps mean?** *(Pavan)*
CMHC grades each estimate from "a" (excellent) to "d" (use with caution), and suppresses figures too unreliable to publish. Suppressed figures show as gaps, not zeros. The zone panel on the Story 2 dashboard says when a figure is rated "d".

## The findings

**8. If Windsor has the cheapest rent, how can it be less affordable?** *(Dhritiben)*
- **Rent:** Windsor's 2-bedroom ($1,454 for apartments) is the lowest of the five cities.
- **Incomes:** Windsor renters' incomes are lower too. The median renter household earned $48,400.
- **Share of income:** the average 2-bedroom ($1,451) takes 36% of that, the same share as in Hamilton.
- **Who can't afford it:** it needs about $58,000 a year to stay under 30%, and 60.7% of Windsor renter households earn less.

So cheaper is not the same as affordable.

**9. Why use the 30% rule?** *(Dhritiben)*
It is Statistics Canada's and CMHC's standard measure of shelter-cost burden, so our figures can be checked against theirs and compared across cities. It is a threshold, not a verdict: the dashboards also show how burden falls with income, from 89% of renters under $10,000 to under 2% from $100,000.

**10. Vacancy went up. Doesn't that mean the market is improving?** *(Romit)*
For finding a place, yes: apartment vacancy recovered from 1.8% in 2022 to 3.7% in 2025. For cost, no: the 2-bedroom rent rose every year, from $949 in 2019 to $1,454 (+53%). The units the lowest-income fifth of renters can afford are the scarcest, at 2.3% vacant.

**11. Is Windsor building enough housing?** *(Charmiben)*
Not for the growth it had. Windsor completed 5,666 homes against about 9,534 needed for its 2016–2021 population growth. That is 59%, the lowest of the five cities. Starts peaked at 2,157 in 2024, fell to 1,262 in 2025, and January to September 2026 is 21% behind 2025.

**12. How did you estimate "homes needed"?** *(Charmiben)*
Population growth from the 2016 and 2021 Censuses, divided by the 2021 average household size. Completions are not net of demolitions or conversions, so the ranking of the five cities is more reliable than the exact share. We say so on the dashboard.

**13. Is the 2030 projection a forecast?** *(Pavan)*
No, it is a set of scenarios. Each takes the rent pace of 2015–2020 or of 2020–2025, and renter incomes growing 2%, 3% or 4% a year. In the central scenario, the share of Windsor renters priced out of a 2-bedroom rises from 52% to 63% by 2030. It rises in all six scenarios, to between 51% and 68%.

**14. Why these comparison cities?** *(Pavan)*
London, Kitchener-Cambridge-Waterloo, Hamilton and St. Catharines-Niagara are the Ontario cities closest to Windsor in size for which CMHC publishes the same full rental market tables. Oshawa is closer in size but has no full CMHC report. Toronto is added only as a reference point, not as a peer (`docs/comparator_cmas_justification.md`).

## The system

**15. Why Superset and not Power BI or Tableau?** *(Charmiben)*
The supervisor asked for free, open-source, web-based tools, and the university already runs Superset. Anyone can view it in a browser without a licence. We build every dashboard by script, so the same code builds on our laptops (Superset 3.1) and on the university server (Superset 6).

**16. Why are the dashboards opened in a new tab instead of shown inside the website?** *(Charmiben)*
The university's Superset needs a UWindsor login and blocks embedding in other sites. The website embeds them locally with guest tokens, and that code is ready. On the university server we use a link instead, until the administrator allows embedding.

**17. Can the public see it?** *(Dhritiben)*
On campus or through the VPN, yes. The website is at whva.cs.uwindsor.ca and needs no login. The dashboards on apss need a UWindsor login. Public access from outside the university would need the university's agreement: that is our first recommendation for future work.

**18. How did four people work on it without breaking each other's work?** *(Dhritiben)*
- **Branches and checks:** one branch per task and a pull request for every change, with automated tests that must pass before merging. 144 pull requests were merged by the end of November.
- **Decision log:** every decision went in a log with its reason, 60 in total.
- **Supervisor updates:** a weekly status note went to the supervisor, written in rotation.

**19. Could someone else run this after you leave?** *(Romit)*
Yes, and we tested it. On December 1 a fresh clone, built by following only the setup guide, gave the same six dashboards and the same data. That takes about 15 minutes of build time, plus downloads. The report's section 9 and `docs/setup_guide.md` are written for the next team, and the release is tagged `v1.0`.

**20. What would you do with more time?** *(Pavan)*
- **Newer incomes:** add the 2026 Census incomes, plus yearly tax-filer incomes, so rent growth can be compared with income growth every year.
- **Public dashboards:** make them public and embedded.
- **Scenario tool:** let readers set their own assumptions for 2030.
- **Secondary rentals:** cover the secondary rental market.
- **Accessibility and language:** a full accessibility audit and a French version.

## If we don't know the answer

Say so, and say where the answer would come from: "We didn't measure that; the source would be …". Don't guess a number. Every figure we show is in the report and the dashboards.
