# Release Notes: Windsor Housing Visual Analytics v1.0

**Released:** December 1, 2026 · **Tag:** `v1.0` · **Course:** COMP-8977 Internship/Project-2, Fall 2026, University of Windsor · **Team 1:** Dhritiben Patel, Romit Patel, Pavan Rella, Charmiben Patel · **Supervisor:** Dr. Andreas Maniatis

v1.0 is the final, submitted version of the project, built between October 7 and December 1, 2026. It is the code-freeze version of November 27 plus the documentation and the one recorded fix that followed (see [final_acceptance_review.md](final_acceptance_review.md)).

## What is in this release

| Part | Contents |
|---|---|
| Data pipeline (`etl/`) | 27 official source files from Statistics Canada and CMHC. A schema guard checks each file's structure before loading. There is one extract per source, a validated warehouse load, and a weekly refresh that downloads the tables that change |
| Warehouse (`sql/`) | A PostgreSQL star schema: 8 dimensions, 9 fact tables and 59 views. Every measure is defined once, in a view |
| Dashboards | Six Apache Superset dashboards (Executive Overview and Stories 1–5), with 38 tabs that each fit one screen, 109 charts, filters and cross-filtering. All are built by script (`etl/build_all_dashboards.py`) on Superset 3.1 or 6 |
| Website (`web/`) | React (Vite): a home page with "the story in four charts", five story pages with their own key-finding charts, methodology and sources, and the team and supervisor. It works on phones and has 0 WCAG 2.1 AA violations |
| Token API (`api/`) | Issues guest tokens so the website can embed dashboards (used locally; ready for when the university allows embedding) |
| Deployment (`deploy/`, `docker/`) | Docker Compose for local use. The university setup: nginx with HTTPS, firewall rules, a nightly verified backup, an uptime check, and restore, load and reproducibility tests |
| Documentation (`docs/`) | Final report (`Group1_Project_Report_S26.pdf`), design document (8-page and full versions), setup guide, deployment guide, architecture, data dictionary, decision log (60 decisions), demo script, presentation outline and test results |

## The five stories (data to October 2025; construction to September 2026)

1. **Who faces the greatest affordability pressure?** Renters: 34.8% spend 30% or more of income on shelter, against 10.9% of owners. Both match Statistics Canada's own published figures exactly.
2. **What is happening in Windsor's rental market?** Vacancy recovered from 1.8% (2022) to 3.7%, but the average 2-bedroom rent rose 53% since 2019, to $1,454.
3. **Is Windsor building enough housing?** Starts surged in 2024 and fell back; rental starts in 2026 are low.
4. **How does Windsor compare with similar cities?** Still the cheapest of five Ontario cities, but its rent rose fastest since 2019.
5. **Combined Analysis.** About 6 in 10 Windsor renters cannot afford the average 2-bedroom. Windsor built 59% of the homes its 2016–2021 population growth needed.

## Quality at release

- **Automated tests:** 226, run on every pull request with GitHub Actions (pre-commit, pytest, web lint and build).
- **Reproducibility:** a fresh clone rebuilt the same six dashboards and the same warehouse, value for value ([reproducibility_test.md](reproducibility_test.md)).
- **Backup and load:**
  - the nightly backup restored in full (18 tables, 59 views);
  - median page time stayed under 0.1 s with 10 visitors at once ([load_test_results.md](load_test_results.md)).
- **Accessibility and layout:** 0 automated accessibility violations on the live site; all 38 dashboard tabs fit one screen.

## Changes since the code freeze (November 27)

- The final project report and its corrections (#155, #160).
- The goals and sprint-process slides (#156, #161).
- The reproducibility test, and a fix so `etl/fetch_raw_data.py` carries on when a source moves a file (#157). This is recorded as the one exception to the freeze.
- The final acceptance review (#158).
- The 8-page design document (#159).

## Known limitations

- **Login needed for the dashboards:** the website and dashboards are reachable on the UWindsor network or VPN, and the dashboards need a UWindsor login. The website therefore links to each dashboard instead of embedding it.
- **Incomes are from 2020** (the 2021 Census), while rents run to 2025. Combined figures say so, and should be read as an upper bound.
- **Purpose-built rentals only:** the rent data covers purpose-built rentals, not condominium or secondary rentals.
- **Seven files are saved by hand:** the Census Profile, CMHC's quarterly workbook, three CMHC portal exports and, since December 2026, CMHC's 2019 and 2020 Canada workbooks.
- **New data is available:** Statistics Canada has published October 2026 construction data. Loading it is a normal refresh.

## Getting started

- **Local install:** [setup_guide.md](setup_guide.md), about two hours from an empty laptop.
- **University servers:** [deploy_university.md](deploy_university.md).
- **Handover to the next team:** section 9 of the final report.
