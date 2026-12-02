<!-- titlepage -->
**Windsor Housing Visual Analytics:**
**Housing Affordability, Rental Conditions and Housing Supply in the Windsor Census Metropolitan Area**

Group 1 Project Report

Dhritiben Patel, Romit Patel, Pavan Rella and Charmiben Patel

School of Computer Science, University of Windsor

COMP-8977: Internship/Project-2, Fall 2026

Supervisor: Dr. Andreas Maniatis

Course Instructor: Dr. Prashanth C. Ranga

December 2, 2026
<!-- /titlepage -->

# Acknowledgments

We thank our supervisor, Dr. Andreas Maniatis, for his guidance throughout the project. His reviews changed the project for the better: he asked us to rely only on official data, to make the five stories answer questions together rather than as four separate pieces, to keep every dashboard readable on a single screen, and to compare the years before and after the pandemic. We also thank our course instructor, Dr. Prashanth C. Ranga, for the structure of the course, the milestones and the feedback at each review.

We are grateful to the School of Computer Science and its technical staff for providing the University of Windsor PostgreSQL server, the shared Apache Superset service and the virtual machine on which the project now runs, and for setting up the database connection we needed. Finally, we acknowledge Statistics Canada and the Canada Mortgage and Housing Corporation (CMHC), whose open data made the project possible.

# Abstract

Housing affordability in Windsor, Ontario, cannot be judged from a single number: it depends on what households earn, what rent costs, how easy it is to find a vacant unit and how many new homes are built. These measures are published by Statistics Canada and CMHC in different formats, for different years and at different geographies, and no public tool brought them together for Windsor. This project built a free, web-based visual analytics system that does. A Python pipeline checks, reshapes and loads 27 official files into a PostgreSQL star-schema warehouse of 8 dimension tables, 9 fact tables and 59 SQL views, in which every measure is defined once. Six Apache Superset dashboards (38 tabs, each fitting one screen) and a React website that tells five stories in plain language read the same views, so their numbers always agree. The system is deployed on University of Windsor servers with HTTPS, nightly verified backups and uptime monitoring. The analysis answers five questions. Renters carry most of the affordability pressure (34.8% spend 30% or more of income on shelter, against 10.9% of owners). Apartment vacancy recovered from 1.8% in 2022 to 3.7% in 2025, but the two-bedroom rent rose 53% since 2019. Construction peaked in 2024 and is falling. Windsor remains the cheapest of five comparable Ontario cities, yet joining the datasets shows that it is cheaper, not more affordable: 61% of its renter households cannot afford the average two-bedroom, and Windsor built only 59% of the homes its 2016–2021 population growth needed. The report describes the method, implementation, results, challenges and guidance for the team that continues the project.

*Keywords:* housing affordability, visual analytics, data warehouse, ETL, Apache Superset, PostgreSQL, React, Windsor

<!-- toc -->

<!-- lof -->

<!-- lot -->

# 1 Introduction

## 1.1 The Problem

Whether a household in Windsor can afford its housing depends on several things at once: how its **income** and **tenure** (renting or owning) meet the **rents** it faces, how easy it is to find a vacant unit, and whether **new housing** is being built fast enough to keep up with population growth. The data for each of these exists, but it is published by two agencies, Statistics Canada and the Canada Mortgage and Housing Corporation (CMHC), in different formats (CSV tables, formatted Excel workbooks and portal exports), at different geographies (the Census Metropolitan Area, CMHC rental zones, provinces) and on different schedules (the Census every five years, the Rental Market Survey every October, construction counts every month). A resident, journalist, student or city planner who wants the whole picture has to find, download and reconcile these sources on their own.

## 1.2 Objective

The project's objective was to build a free, public, web-based tool that answers five questions about housing in the Windsor Census Metropolitan Area (CMA), with every number traced to its official source.

Table: The Five Stories and Their Main Data Sources

| Story | Question | Main sources |
|---|---|---|
| 1 | Who faces the greatest affordability pressure? | Census 2021, shelter cost by income and tenure (Statistics Canada 98-10-0252-01) |
| 2 | What is happening in Windsor's rental market? | CMHC Rental Market Survey, Windsor, 2020–2025, by zone and unit size |
| 3 | Is Windsor building enough housing? | CMHC starts and completions (Statistics Canada 34-10-0154-01); CMHC intended-market tables |
| 4 | How does Windsor compare with similar markets? | CMHC Rental Market Survey, Canada, 2019–2025; Statistics Canada 34-10-0133-01 and 34-10-0130-01; Census Profile 2021 |
| 5 | Combined Analysis: how do affordability, rental conditions and supply fit together? | Joins the sources above for Windsor and four comparison cities |

## 1.3 Scope

Table: Project Scope

| In scope | Out of scope |
|---|---|
| Windsor CMA and its 7 CMHC rental zones; 4 comparison CMAs (London, Hamilton, Kitchener-Cambridge-Waterloo, St. Catharines-Niagara); Toronto and the 32 Canadian CMAs for two comparisons | Neighbourhood or postal-code detail |
| Official open data only (Statistics Canada and CMHC) | Scraped listings (Kijiji, Facebook Marketplace) |
| Batch refresh when the agencies publish new files | Real-time data |
| Descriptive analytics plus one clearly labelled scenario projection ("Windsor 2030") | Price prediction, machine learning, chatbots |
| A public, read-only website and interactive dashboards | User accounts, editing data from the website |

## 1.4 What Was Delivered

- A **data warehouse** in PostgreSQL (8 dimension tables, 9 fact tables and 59 SQL views), loaded by a Python pipeline from 27 source files, each checked against a saved snapshot of its structure before anything is loaded.
- **Six Apache Superset dashboards** (an Executive Overview and one per story) with 38 tabs, each fitting one screen, with filters and click-to-filter (cross-filtering).
- A **React website** that tells each story in plain language, draws the key findings as its own charts and opens the matching dashboard.
- **Deployment on University of Windsor servers**: the data in the university's PostgreSQL database, the dashboards on its shared Superset (apss) and the website on the team's server (whva), with HTTPS, nightly verified backups and uptime monitoring.
- **Documentation**: design document, deployment document, user guide, data dictionary, decision log (60 recorded decisions), setup guide for new team members and this report.

## 1.5 Team

Table: Team Members and Roles

| Member | Role | Main responsibilities |
|---|---|---|
| Dhritiben Patel | Project Manager and Data Analysis Lead | Plan and weekly rhythm; Story 1 (affordability) and Story 5 (combined analysis); website design; move to the university servers |
| Romit Patel | Data Engineering Lead | Pipeline and weekly refresh with the schema guard; Story 2 (rental market) and its dashboard |
| Pavan Rella | Analytics and Visualisation Lead | Story 4 (comparison) and its ten-year view; filter standards; KPI consistency; Superset performance |
| Charmiben Patel | Front-end and Deployment Lead | Website and dashboard embedding; Executive Overview and Story 3 (supply); accessibility; publishing the website on the university server |

## 1.6 Structure of This Report

Section 2 explains why the project matters. Section 3 reviews the background: affordability measures, the data sources and their limits, related work and the tools. Section 4 describes the method, and Section 5 presents the flow charts of the system, the pipeline and the release process. Section 6 gives the implementation details. Section 7 presents the results, with figures from the dashboards and website and the testing and evaluation. Section 8 lists the challenges faced, Section 9 is the help file for the next team, and Section 10 concludes with recommendations for future work. The appendices list the repository links, the datasets used, the source-code commenting conventions, the team's contributions and the decision log.

# 2 Motivation

Housing costs are one of the most discussed issues in Canada, and Windsor is often described as one of the most affordable large cities in Ontario. That description rests mostly on rent levels. Rent alone, however, says nothing about whether the people who rent in Windsor can pay it: a city can be cheap and still unaffordable if its renters earn less. Answering that question requires joining income data from the Census with rent data from CMHC, and joining construction data with population growth to see whether supply kept up. These joins are exactly what the separate publications do not do.

The project was motivated by four observations:

1. **The data exists but is scattered.** The Census, the Rental Market Survey and the construction tables are free and official, but each must be found, downloaded and reshaped before it can be compared with the others.
2. **Public discussion relies on single numbers.** A headline rent or vacancy rate hides who is under pressure. Breaking the data down by tenure, income, household type, zone and unit size shows where the pressure falls.
3. **Comparison needs like-for-like data.** Comparing Windsor with other cities is only meaningful when the same measure, scope and year are used for all of them; this is easy to get wrong when combining tables by hand.
4. **Trust matters.** For a public audience, every number must be traceable to its official source and must match the agency's own published figures. The supervisor stressed this from the first meeting, and it ruled out scraped listings, AI-generated estimates and forecasting.

The result is meant to be useful to residents deciding where to rent, students studying the local market, housing organisations preparing reports and city staff who need a quick, sourced overview.

# 3 Background Study

## 3.1 Housing Affordability Measures

The project uses the measures the two agencies themselves publish, so that its figures can be checked against theirs.

- **Shelter-cost-to-income ratio.** Statistics Canada counts a household as having an affordability problem when it spends **30% or more** of its total before-tax income on shelter (rent or mortgage, utilities, condominium fees and property taxes). Households with no or negative income have no ratio and are reported as "not applicable" (Statistics Canada, 2022a).
- **Vacancy rate.** The share of purpose-built rental units that were vacant and available for rent at the time of CMHC's October survey. A lower rate means a tighter market (CMHC, 2025).
- **Average rent.** CMHC's average monthly rent of surveyed units. CMHC also publishes the rent of vacant units separately, which is closer to what a new tenant pays.
- **Turnover rate.** The share of occupied units whose tenant changed in the previous 12 months.
- **Rental universe.** The number of units in purpose-built rental buildings with three or more units.
- **Housing starts and completions.** CMHC's monthly count of new units whose construction began or finished, by dwelling type and, separately, by intended market (homeownership, rental, condominium, co-operative).

## 3.2 Data Sources and Their Limits

Table: Data Sources Used

| Source | Publisher | Years | Geography | Used for |
|---|---|---|---|---|
| Shelter cost by income and tenure (98-10-0252-01) | Statistics Canada, Census 2021 | 2021 (incomes for 2020) | Windsor CMA | Stories 1 and 5 |
| Census Profile 2021 (98-401-X2021002) | Statistics Canada | 2016, 2021 | Every CMA | Population, households, renter burden; Stories 3–5 |
| Housing indicators by age (98-10-0241-01) | Statistics Canada | 2021 | 5 cities | Young renters, Story 5 |
| Rental Market Survey, Windsor | CMHC | October 2020–2025 | 7 zones | Story 2 |
| Rental Market Survey, Canada | CMHC | October 2019–2025 | Every major CMA | Stories 2, 4 and 5 |
| Rents and vacancy (34-10-0133-01, 34-10-0130-01) | CMHC, republished by Statistics Canada | 2015 onward | Every CMA | Ten-year comparison, Story 4 |
| Starts and completions (34-10-0154-01) | CMHC, republished by Statistics Canada | Monthly from 2016 | Windsor CMA | Story 3 |
| Starts and completions by intended market | CMHC Housing Market Information Portal | 2023 onward | Windsor CMA | Story 3 |

The Census tables come from Statistics Canada (2022b, 2022c), the construction counts from CMHC as republished by Statistics Canada (2026), and the rental survey from CMHC (2025). Three properties of these sources shaped the design, and each is stated wherever it matters on the dashboards:

1. **Scope differs between tables.** CMHC publishes Windsor's figures both for apartments only and for apartments and row houses together, but its city comparisons only for apartments. The same measure can therefore differ slightly: Windsor's October 2025 vacancy is 3.7% for apartments and 3.6% for apartments and row houses. Every chart now names its scope.
2. **Figures are revised.** When CMHC moved to 2021 Census CMA boundaries in 2022, it revised the previous year: Windsor's October 2022 two-bedroom rent is $1,197 in the 2022 report and $1,174 in the 2023 report. The pipeline keeps the later, revised figure.
3. **Census counts are randomly rounded** to a multiple of 5, so parts do not always add up to the published total. Rates use the published total as the denominator.

## 3.3 Related Work

Several public tools already present parts of this picture. CMHC's Housing Market Information Portal offers interactive tables and charts of rents, vacancy and construction for every CMA, but it presents each survey separately and does not join rental data with Census incomes. Statistics Canada's data tables and the Census Profile give the income and shelter-cost side, again as separate tables. Municipal and regional housing reports, such as housing needs assessments prepared for Ontario municipalities, combine several sources but are static documents published every few years. Research on dashboard design stresses that a dashboard should answer a clear question at a glance, avoid clutter and show context (Few, 2013), and that the choice of chart should follow the task and the data type (Munzner, 2014).

This project's contribution is to join these official sources in one warehouse, so that questions such as "how many Windsor renters cannot afford the average two-bedroom?" or "did construction keep up with population growth?" are answered from the data itself, and to present the answers both as a narrative website and as interactive dashboards that always show the same numbers.

## 3.4 Tools and Technologies

The system is built from free, open-source tools (Apache Software Foundation, n.d.; Docker Inc., n.d.; GitHub, n.d.; Meta Open Source, n.d.; NGINX, n.d.; PostgreSQL Global Development Group, n.d.; Vite, n.d.). The table below lists each tool and why it was chosen.

Table: Tools and Why They Were Chosen

| Tool | Role | Why it was chosen |
|---|---|---|
| Python 3.12 (pandas, openpyxl, SQLAlchemy, requests) | Extract, reshape, validate and load the source files; build the dashboards through Superset's API | Reads both Statistics Canada CSV files and CMHC's formatted Excel workbooks; easy to test |
| PostgreSQL (16 locally, 15 at the university) | The data warehouse | Handles the 5-million-row Census table; SQL views define each measure once; provided by the university |
| Apache Superset (3.1 locally, 6 at the university) | Interactive dashboards | Free, open source and web-based, as the supervisor asked (instead of Power BI or Tableau); provided by the university |
| React with Vite | The public story website | Full control over the story text, layout, accessibility and the site's own charts |
| Docker Compose | Local PostgreSQL, Superset and Redis | The same stack on every team member's laptop |
| nginx on Debian 13 | Serves the website over HTTPS on whva | Standard, light web server; strong TLS and security-header settings |
| Git, GitHub and GitHub Actions | Version control, pull requests and automated checks | Every change reviewed and tested before it reaches the main branch |
| Jira | Sprint board and task tracking | Course requirement; weekly sprints |

# 4 Methodology and Approach

## 4.1 Development Process

The team worked in weekly sprints from October 7 to late November 2026. Each sprint started from the sprint board and ended with a status note to the supervisor (October 16, October 23, November 5 and November 18), written in rotation by each team member. The project followed four rules:

- **One branch per body of work**, a pull request, automated checks, then a merge into the main branch. By the end of November, 144 pull requests had been merged.
- **Dashboards as code**: no dashboard is edited by hand; each is created by a Python script, so it can be rebuilt on any Superset.
- **Every measure defined once**, as a SQL view, and read by both the dashboards and the website.
- **Every decision recorded** in the decision log with its date and reason (60 entries, D1–D60).

Table: Project Timeline

| Date (2026) | Milestone |
|---|---|
| October 7 | Project start; Superset, PostgreSQL and React chosen (D1–D3); star schema (D6) |
| October 16 | Sprint 1 review: data acquired, first extracts and warehouse |
| October 22 | Automated checks required on every pull request (D15) |
| October 23 | Sprint 2: analytics layer complete for all four stories |
| October 29 | Filter standards for every dashboard (D17) |
| November 4–6 | Story 5 redesigned around combined questions (D21, D32); interim demo on November 5 |
| November 11 | Ten years of rent and vacancy for five cities (D36); every dashboard split into one-screen tabs (D37) |
| November 12 | Decision to move to the university's services (D46); dashboards build on Superset 3.1 and 6 (D40) |
| November 13 | Server hardening: HTTPS, secrets, backups, firewall rules (D48) |
| November 18 | Website live on whva (D51) |
| November 19–20 | "Windsor 2030" scenarios (D52); reference-dashboard alignment (D55–D59); load test and restore test; Superset 6 bar-chart fix (D60) |
| November 26 | Final demonstration to the supervisor |
| December 2 | Final report |

## 4.2 From Questions to Measures

Each story started as a question from the project proposal. The question was broken into sub-questions a chart can answer, and each sub-question into a measure with a stated formula and source. The measures are defined once, as SQL views in `sql/story<n>_views.sql`, so the dashboards and the website show identical numbers.

Table: Key Measures and Formulas

| Measure | Formula |
|---|---|
| Shelter-cost burden | Households spending 30% or more on shelter ÷ households with a shelter-cost ratio, by tenure, income group and household type (Statistics Canada's method) |
| Affordability gap | Renter burden − owner burden (23.8 points); renter burden ÷ owner burden (3.18) |
| Income needed for a rent | Monthly rent × 12 ÷ 0.30 |
| Renters who cannot afford a rent | Renter households whose income is below the income needed, counted across the Census $10,000 income bands |
| Starts per 1,000 households | Yearly starts ÷ (2021 private households ÷ 1,000) |
| Homes needed for population growth | (2021 population − 2016 population) ÷ people per household in 2021 |
| Rent index | A city's rent ÷ its own 2019 (or 2015) rent × 100 |

## 4.3 Comparison Design

Comparisons are kept like-for-like:

- **Comparison cities.** Windsor is compared with four Ontario CMAs of similar size and economy: London, Hamilton, Kitchener-Cambridge-Waterloo and St. Catharines-Niagara. Toronto is added for the 2019–2025 rent and vacancy comparison, and the 32 Canadian CMAs in CMHC's national report for the 2021 rent-versus-burden comparison.
- **Same scope and period on one chart.** A chart never mixes apartment-only and apartment-plus-row-house figures, or two survey years, without saying so in its title or note.
- **Before and from the pandemic.** At the supervisor's request, Stories 3 and 4 compare the five years 2016–2020 (2015–2020 for rents) with the five years from 2020.
- **Year to date.** The current year is compared with the same months of earlier years, never with full years.

## 4.4 Combining the Stories (Story 5)

Story 5 exists because of supervisor feedback in early November: the first four stories each rested on one person's dataset and read as four separate projects. Story 5's views join fact tables that were loaded separately for Stories 1–4, through shared keys (city, year, tenure, income band).

Table: The Eight Combined Questions of Story 5

| Combined question | Data joined | Result |
|---|---|---|
| 1. Can renters afford the average rent? | Renter incomes (Story 1) + rents (Story 2) | 61% cannot afford the average two-bedroom ($1,451 needs about $58,000 a year) |
| 2. Affordable, or only cheap? | Incomes and burden (Story 1) + city rents (Story 4) | Lowest rent, but a two-bedroom takes 36% of the median renter's income, the same as Hamilton |
| 3. Did new homes ease the market? | Completions (Story 3) + vacancy and rent (Story 2) | Vacancy fell to 1.8% in 2022 when few homes were finished, then recovered |
| 4. Building as much as peers? | Starts (Story 3) + comparison cities + households | 8.4 starts a year per 1,000 households, the fewest of the five |
| 5. Keeping up with population? | Completions + Census population 2016 and 2021 | 59% of the homes needed were built, the lowest of the five |
| 6. Can young renters afford it? | Renters by age + Story 1 measure | 46.5% of renters aged 15–24 are over the 30% line |
| 7. How big is the rental market? | CMHC rental units + Census renter households | 44 rental units per 100 renter households, second lowest |
| 8. Windsor 2030 | Rent trends (Story 4) + incomes (Story 1) | Priced out of a two-bedroom: 52% now, 63% by 2030 (central scenario) |

The "Windsor 2030" tab projects, under clearly stated scenarios, how many renters could be priced out of a two-bedroom: each city's rent grows at its own past yearly pace (2015–2020 or 2020–2025), and renter incomes grow by an assumed 2%, 3% or 4% a year. It is presented as a range of scenarios, not a forecast.

## 4.5 Quality Assurance

Table: Quality Checks

| Check | Where | What it catches |
|---|---|---|
| Schema guard | `etl/schema_guard.py`, before every refresh | A source file whose columns, sheets or header rows changed; nothing is loaded until it is resolved |
| Extract checks | Each `extract_*.py` | Missing cities or years, parts that do not add up to the total, unexpected layouts |
| Load validation | `etl/validate_rental_market_data.py` | Row counts, value ranges, duplicate keys, CMHC reliability letters |
| Validation against published figures | Story 1 "Data Validation" tab | Our computed renter and owner burden against the Census Profile's own (34.8% and 10.9%, difference 0.0) |
| Cross-story consistency | Data tests | The same figure agrees wherever it appears (renter burden, rent, vacancy, starts) |
| Automated tests | 224 tests, GitHub Actions | Parsing, checks, refresh logic, views, website export |
| Dashboard checks | Browser automation | Every tab loads without errors, fits one screen, and every filter works on every tab |

## 4.6 Design Principles

Each dashboard is split into tabs that fit one screen; each tab answers one sub-question and ends with a short "What it shows" note whose numbers are read from the warehouse when the dashboard is built, so they cannot drift from the charts. Windsor is always shown in blue and the comparison cities in grey. The website follows a "read, then explore" order: each story page gives the question, the answer in plain language, the key figures and the site's own chart, and only then the link to the dashboard. Every chart on the website has its numbers in a table, and the site works with a keyboard, a screen reader and on a phone.

# 5 Flow Charts

## 5.1 System Architecture

Figure 1 shows how the parts of the system fit together. Official files are checked and loaded by the Python pipeline into the PostgreSQL warehouse. The dashboards query its views directly, and the website's figures are exported from the same views, so both always agree. Visitors read the website and open the dashboards from it.

![System Architecture](report_images/flow_architecture.png)

## 5.2 Data Pipeline

Figure 2 shows one run of the pipeline. Two checks can stop a run: the schema guard, before any file is read, and the extract checks, before anything is loaded. A stopped run writes an alert and changes nothing, so the dashboards keep the last good data.

![Data Pipeline With Its Two Safety Checks](report_images/flow_pipeline.png)

## 5.3 Development and Release Process

Figure 3 shows how a change moves from a task to the production servers. Every change passes the automated checks before it is merged, and every release ends with health checks. A failed check leads to a rollback, either to the previous website build or to the previous night's database backup.

![Development and Release Process](report_images/flow_release.png)

# 6 Implementation Details

## 6.1 Components

Table: System Components

| Component | Size | Notes |
|---|---|---|
| Data pipeline (`etl/`) | 27 source files; one extract per source; warehouse load; refresh orchestration | Every source checked by the schema guard before loading; the weekly refresh downloads the tables that change |
| Warehouse (`sql/`) | 8 dimensions, 9 fact tables, 59 views | Every measure defined once, in a view |
| Dashboards | 6 dashboards, 38 tabs, about 100 charts | Built entirely by script (`etl/build_*_dashboard.py`) |
| Website (`web/`) | React (Vite): home page, five story pages, methodology and sources | Its numbers are exported from the same views as the dashboards |
| Token API (`api/`) | Small Python service | Issues guest tokens when dashboards are embedded; ready for when the university allows embedding |
| Deployment (`deploy/`) | nginx, firewall rules, backup, uptime check, restore test, load test | University PostgreSQL, Superset 6 (apss) and the whva server |

## 6.2 Data Pipeline

The pipeline runs in seven stages:

1. **Acquire.** `etl/fetch_raw_data.py` downloads the 22 files that a script can download (Statistics Canada tables and CMHC rental workbooks) into `data/raw/`, unchanged. Five files must be saved by hand: the Census Profile (its site refuses scripted downloads), CMHC's quarterly workbook (renamed each quarter) and three exports from CMHC's Housing Market Information Portal. If a source moves a file, the script reports that download as failed, carries on with the others and names the page to save it from by hand; in the reproducibility test of December 1, CMHC's 2019 and 2020 Canada workbooks had to be saved this way.
2. **Guard.** `etl/schema_guard.py` compares every file's columns, sheets and header rows with the snapshot in `etl/configs/source_schemas.json`. Numbers inside headers are ignored, so a new edition with new years passes, while a renamed, added, removed or reordered column stops the run.
3. **Extract and reshape.** One script per source (`extract_*.py`) writes a tidy, long-format CSV to `data/staging/`: one row per measure, place, category and period. Agency symbols are handled explicitly; for example, CMHC's `**` (suppressed) becomes empty, and `-` (nil) becomes 0.
4. **Load.** `etl/load_warehouse_facts.py` loads the staging files into the `warehouse` schema.
5. **Validate.** The rental data is checked again after loading, and the results are written to `docs/data_quality_report.md`.
6. **Model.** `etl/apply_sql_views.py` re-creates the 59 views, one file per story.
7. **Publish.** `etl/register_superset_datasets.py` registers the views in Superset; one builder script per dashboard creates or updates its charts, tabs, filters, colours and notes; `etl/export_site_highlights.py` writes the website's figures from the same views.

`etl/scheduled_refresh.py` runs the whole pipeline in one command (weekly by schedule). Any failure stops the run, writes an alert to `logs/refresh_alerts.log` and, if configured, posts it to a Teams or Slack webhook.

## 6.3 Data Warehouse

The warehouse is a star schema. Eight dimension tables (geography, period, tenure, income band, household type, zone, bedroom type and dwelling type) are shared by the fact tables. Four fact tables link to the dimensions through foreign keys; the five city-level and construction fact tables carry the city code and year directly. The Story 5 views join everything on these shared keys.

Table: Fact Tables of the Warehouse

| Fact table | One row is | Rows | Stories |
|---|---|---|---|
| `fact_shelter_cost` | Income band × tenure × household type × shelter-cost category, 2021 | 90,720 | 1, 5 |
| `fact_rental_market` | Zone × unit size × survey × dwelling scope × measure | 2,655 | 2, 5 |
| `fact_windsor_starts_completions` | Month × activity × dwelling type, from January 2016 | 1,935 | 3, 5 |
| `fact_starts_completions` | Province × quarter × activity × dwelling type | 50 | Overview |
| `fact_census_profile` | Census characteristic × geography | 360 | 3–5 |
| `fact_rental_market_comparison` | Comparison city × measure × survey | 36 | 4 |
| `fact_peer_cma_context` | City × source × measure × category × year | 1,273 | 4, 5 |
| `fact_cma_canada` | Canadian CMA × measure × year | 1,008 | 2, 4 |
| `fact_windsor_intended_market` | Period × activity × intended market | 29 | 3 |

## 6.4 Dashboards as Code

Superset dashboards are usually built by clicking. In this project, every chart, tab, filter, colour and note is created by a Python script that logs in to Superset's REST API and creates or updates each object. This brought four benefits:

- **Reproducible.** A fresh Superset gets all six dashboards in about five minutes.
- **Reviewable.** A dashboard change is a code change in a pull request.
- **Portable.** The same scripts build on Superset 3.1 (laptops) and Superset 6 (the university), with one compatibility module, `etl/superset_compat.py`, for the differences. One example: Superset 6 reserves about 170 pixels for a zoom slider and axis titles on horizontal bar charts, which squeezed the bars; the module turns the slider off and removes the margin of untitled axes.
- **Notes that cannot drift.** The "What it shows" note under each tab computes its numbers from the warehouse when the dashboard is built.

The builder also sets cross-filtering. For example, on Story 2's "Explore by Zone" tab, clicking a zone name in the Zone Snapshot table filters the other zone charts on the tab to that zone.

## 6.5 Website

The website is a React application built with Vite. It has a home page with the five questions and "The story in four charts", five story pages, a methodology page and a sources page, and a "Meet the team" section with the project supervisor. Each story page follows the same layout: the question, a plain-language answer, key figures, the site's own chart with its numbers as a table, "About this data" and **Open the dashboard**. The site's figures come from `web/src/data/`, exported from the warehouse views, so no number is typed by hand.

The website was designed to embed the dashboards with guest tokens, and this works on the local stack. The university's Superset, however, sends `X-Frame-Options: SAMEORIGIN` and requires a UWindsor login, so the production site is built in **link mode** (`VITE_EMBED_MODE=link`): each story page shows a card that opens its dashboard on apss. Embedding can be switched back on with one build setting once the university allows it.

## 6.6 Deployment on University Servers

The original plan was a commercial host. Oracle Cloud's free tier could not be used because account sign-up was rejected, and Render's free database expires after 30 days. On November 12 the team moved to the University of Windsor's services, which cost nothing and keep the data on campus.

Table: Development and Production Environments

| | Development (team laptops) | Production (University of Windsor) |
|---|---|---|
| Database | PostgreSQL 16 in Docker | PostgreSQL 15, database `whva` on psql.cs.uwindsor.ca |
| Dashboards | Superset 3.1 in Docker | Superset 6 at apss.cs.uwindsor.ca (UWindsor login) |
| Website | Vite development server | whva.cs.uwindsor.ca, nginx with HTTPS (Debian 13) |
| Operations | None | Nightly verified backup at 03:30 (14 days kept), uptime check every 5 minutes, restore test |

Laptops cannot connect to the university database because its access rules refuse VPN addresses. The data is therefore exported as one compressed SQL package (about 2 MB), copied to whva and loaded there in a single transaction, so a failed load changes nothing. The dashboards are then built on apss from a laptop with `build_all_dashboards.py --env .env.apss`, and the website is built in link mode and copied to `/var/www/whva`. The full procedure, with commands, checks and rollback steps, is in the Deployment Document and in `docs/deploy_university.md`.

## 6.7 Security

Table: Security Measures

| Area | What is in place |
|---|---|
| Transport | HTTPS only, with the university's certificate (valid to February 1, 2027); HTTP redirected; TLS 1.2 and 1.3 only; HTTP Strict Transport Security (Hodges et al., 2012) and security headers; nginx version hidden |
| Network | Firewall rules allowing only SSH, HTTP and HTTPS, prepared and tested, to be enabled with the administrator's approval |
| Secrets | No password in git: `.env` files are ignored; the backup password is in `~/.pgpass` (`chmod 600`); the token API's login in a root-owned file |
| Access | Dashboards read-only for viewers; only the four team members own and edit them |
| Data | Public, aggregated data only; no personal information |
| Recovery | Nightly backup, checked when taken, and a tested restore |

## 6.8 Automated Checks and Continuous Integration

Every pull request runs three jobs on GitHub Actions: pre-commit hooks (formatting, trailing whitespace, merge conflicts, large files), the Python tests (`pytest`) and the website's lint and production build. A pull request is merged only when all three pass, and the same checks run again on the main branch after each merge.

# 7 Results

## 7.1 Findings by Story

All rates come from official statistics: the 2021 Census (incomes for 2020), CMHC's October Rental Market Survey (to 2025) and CMHC's starts and completions (to September 2026).

Table: Summary of Findings

| Story | Finding | Key evidence |
|---|---|---|
| 1. Who faces the greatest pressure? | Renters, and low-income renters most | 34.8% of renter households spend 30% or more of income on shelter, against 10.9% of owners (3.18 times) |
| 2. The rental market | Easier to find, not cheaper | Apartment vacancy 1.8% (2022) to 3.7% (2025); two-bedroom apartment rent $949 (2019) to $1,454 (+53%) |
| 3. Building enough? | A 2024 peak, now slowing | Starts 2,157 (2024) to 1,262 (2025); January–September 2026 starts 21% behind 2025 |
| 4. Compared with similar cities | Cheapest, but catching up fastest | Lowest two-bedroom rent of five Ontario cities ($1,454) but the fastest rise since 2019 (53%; Toronto 31%) |
| 5. Combined Analysis | Cheaper, not more affordable | 61% of renters cannot afford the average two-bedroom; Windsor built 59% of the homes its growth needed; 52% priced out now, 63% by 2030 (central scenario) |

### Story 1: Who Faces the Greatest Affordability Pressure?

In the 2021 Census, **34.8%** of Windsor's renter households spent 30% or more of their income on shelter, against **10.9%** of owners: a gap of **23.8 percentage points**, or **3.18 times**. Our computed rates match Statistics Canada's published figures exactly. Burden falls steeply with income: below $10,000, 89.3% of renters are over the line; from $100,000, fewer than 2%. Non-family households, mostly people living alone, are the most burdened (43.2% of non-family renters, against 25.8% of family renters), and 3.2% of renter households spend 100% or more of their income on shelter.

![Share of Households Spending 30% or More of Income on Shelter, by Income and Tenure](figures/fig01_story1_burden_by_income.png)
*Note.* Windsor CMA, 2021 Census (2020 incomes). Data from Statistics Canada, Table 98-10-0252-01.

![Renter and Owner Households by Share of Income Spent on Shelter](figures/fig02_story1_severity.png)
*Note.* Data from Statistics Canada, Table 98-10-0252-01.

### Story 2: What Is Happening in Windsor's Rental Market?

Renting has become easier to find but not cheaper. Apartment vacancy fell to **1.8%** in 2022, a very tight market, and recovered to **3.7%** by 2025. The two-bedroom apartment rent rose every year regardless, from **$949** in 2019 to **$1,454** in 2025 (**+53%**). New tenants pay more than sitting ones: a vacant two-bedroom rented for $1,643 in October 2025, against $1,447 for an occupied one. The lowest-income fifth of renters can afford only 22.5% of Windsor's rental units, and those units are the hardest to find (2.3% vacant). Rents differ by $798 a month between zones, from $1,157 in Zone 1 (Centre) to $1,955 in Zone 5 (Amherstburg).

![Windsor Apartment Vacancy Rate, October 2019–2025](figures/fig03_story2_vacancy_trend.png)
*Note.* Data from CMHC Rental Market Survey, Canada, Table 1.0 (2022 as revised).

![Windsor Two-Bedroom Apartment Rent, October 2019–2025](figures/fig04_story2_rent_trend.png)
*Note.* Data from CMHC Rental Market Survey, Canada, Table 1.0 (2022 as revised).

![Vacancy Rate of the Units Each Renter Income Quintile Can Afford, October 2025](figures/fig05_story2_quintile_vacancy.png)
*Note.* Apartments and row houses. Data from CMHC Rental Market Survey, Table 3.1.8.

![Purpose-Built Apartment Units by CMHC Zone, October 2025](figures/fig06_story2_stock_by_zone.png)

### Story 3: Is Windsor Building Enough Housing?

Construction peaked in 2024 and is slowing, while the mix has shifted to apartments and to rental. Starts peaked at **2,157** in 2024 and fell to **1,262** in 2025. From January to September 2026, Windsor started 690 homes and completed 1,029: starts are **21%** behind the same months of 2025 and 60% behind 2024. Rental completions dominate this year (590, or 57% of completions), but only 277 rental homes were started, against 413 for homeownership, so the rental supply now arriving will thin out from 2027.

![Windsor CMA Housing Starts and Completions, 2021–2025](figures/fig07_story3_full_year.png)
*Note.* Data from CMHC via Statistics Canada, Table 34-10-0154-01.

![January–September 2026 Starts and Completions Compared With the Same Months of Earlier Years](figures/fig08_story3_shortfall.png)

![Starts and Completions by Intended Market, January–September 2026](figures/fig09_story3_intended_market.png)
*Note.* Data from CMHC Housing Market Information Portal.

### Story 4: How Does Windsor Compare With Similar Markets?

In October 2025, Windsor's two-bedroom apartment rent ($1,454) was the lowest of the five cities (St. Catharines-Niagara $1,527, London $1,651, Hamilton $1,656, Kitchener-Cambridge-Waterloo $1,832). Since 2019, however, it rose **53%**, more than London (49%), Kitchener-Cambridge-Waterloo (49%), Hamilton (36%) or Toronto (31%). Across 32 Canadian cities in 2021, renters were more likely to be over the 30% line where rents were higher.

![Two-Bedroom Apartment Rent as a Percentage of Each City's 2019 Rent](figures/fig10_story4_rent_index.png)
*Note.* Data from CMHC Rental Market Survey, Canada (2022 as revised).

![Two-Bedroom Rent Against Renter Cost Burden, 32 Canadian CMAs, 2021](figures/fig11_story4_rent_vs_burden.png)
*Note.* Data from CMHC Rental Market Survey (October 2021) and Statistics Canada, Census 2021.

### Story 5: Combined Analysis

Joining the stories shows that **cheaper is not the same as affordable**. The average two-bedroom ($1,451) needs an income of about $58,000; **60.7%** of Windsor's renter households have less. Windsor's two-bedroom rent takes 36% of the median renter's income ($48,400), the same share as Hamilton's: its lower rents are matched by lower renter incomes. Windsor completed 5,666 homes against about 9,534 needed for its 2016–2021 population growth (**59%**, the lowest of the five cities). In the central "Windsor 2030" scenario, the share of renters priced out of a two-bedroom rises from **52%** to **63%** by 2030, and it rises in all six scenarios (51% to 68% by 2030).

![Share of Windsor Renter Households Who Cannot Afford the Average Rent, by Unit Size](figures/fig12_story5_cannot_afford.png)
*Note.* Census 2021 renter incomes (Story 1) against CMHC October 2025 rents (Story 2), apartments and row houses.

![Homes Needed for 2016–2021 Population Growth Against Homes Completed, Five Cities](figures/fig13_story5_homes_needed.png)

![Projected Share of Windsor Renters Priced Out of a Two-Bedroom, 2025–2030, Under Four Scenarios](figures/fig14_story5_2030_scenarios.png)
*Note.* Scenarios, not forecasts. Rent growth at Windsor's own 2015–2020 or 2020–2025 pace; renter incomes +2%, +3% or +4% a year.

## 7.2 Dashboard Snapshots

The six dashboards share one layout: a filter bar on the left, tabs across the top, and in each tab key-figure tiles, charts and a short note. Figures 18 to 25 show one or two tabs of each dashboard; they were captured from the team's development copy, which has the same dashboards and data as the university server.

![Executive Overview Dashboard, "Affordability and Supply" Tab](report_images/dash_overview.png)

![Story 1 Dashboard, "Affordability Gap" Tab](report_images/dash_story1.png)

![Story 2 Dashboard, "Explore by Zone" Tab After Clicking Zone 1 - Centre](report_images/dash_story2_zone.png)
*Note.* The click on the zone name filters the other charts to that zone; the active cross-filter is listed on the left.

![Story 2 Dashboard, "Market Trends" Tab](report_images/dash_story2_trends.png)

![Story 3 Dashboard, "At a Glance" Tab, Year 2025](report_images/dash_story3.png)

![Story 4 Dashboard, "October 2025" Tab](report_images/dash_story4.png)

![Story 5 Dashboard, "1. Afford the Rent?" Tab](report_images/dash_story5_afford.png)

![Story 5 Dashboard, "8. Windsor 2030" Tab](report_images/dash_story5_2030.png)

## 7.3 Website Snapshots

![Website Home Page](report_images/site_home.png)

![Story 2 Page on the Website](report_images/site_story2.png)

![The Website's Own Chart for the Main Story 5 Finding](report_images/site_story5_chart.png)

![The "Meet the Team" Section With the Project Supervisor](report_images/site_team.png)

![Story 1 Page on a Phone (390 Pixels Wide)](report_images/site_phone.png)

## 7.4 Testing and Evaluation

Table: Automated Tests

| Kind | Count | What they check |
|---|---|---|
| Unit tests | 127 | Each extract's parsing of its source layout; the schema guard; the refresh's failure handling; the dashboard helpers; the website export; the Superset compatibility layer; the token API |
| Data tests | 97 | All 59 views run; no duplicate rows; shares add to 100%; zones and unit sizes add to the Windsor total; the same figure is equal in every story; Story 1 matches Statistics Canada; values in plausible ranges |
| Web checks | Lint and build | Code style and that the website builds |

All 224 tests pass. Other checks of the running system:

- **Dashboards:** an automated browser check opened every tab of the six dashboards on both Superset versions and tried every filter on every tab. All 38 tabs load without errors and fit one screen at 1440 × 1000 pixels.
- **Accessibility:** an automated scan against WCAG 2.1 level AA (World Wide Web Consortium, 2018), using axe-core, of all 8 pages of the live website found **0 violations**; the website has no sideways scrolling on a phone.
- **Backup restore (November 20):** the nightly backup restored into an empty database in 2 seconds; all 18 tables matched the live database row for row and all 59 views ran.
- **Reproducibility (December 1):** a fresh clone of the repository, built with Docker by following the setup guide, rebuilt all six dashboards with the same 38 tabs, filters and 109 charts. The warehouse matched the team's install value for value, except for October 2026 construction data published by Statistics Canada after the team's last refresh (`docs/reproducibility_test.md`).
- **Load (November 20):** the results are in the next table.

Table: Load Test of the Live Website

| Visitors at once | Page views | Errors | Median page load (ms) | 95th percentile (ms) |
|---|---|---|---|---|
| 1 | 26 | 0 | 55 | 285 |
| 5 | 124 | 0 | 65 | 205 |
| 10 | 190 | 0 | 73 | 407 |
| 25 | 305 | 0 | 84 | 6,440 |
| 50 | 38 | 0 | 25,893 | 39,757 |

*Note.* Run from one laptop over the university VPN against https://whva.cs.uwindsor.ca, 30 seconds per level, with `deploy/load_test.py`.

Table: Evaluation Against the Project Goals

| Goal | Success criterion | Result |
|---|---|---|
| G1 Visitors can follow each story | 4 of 5 user testers can state each story's finding in one sentence | Sessions planned (`docs/user_testing_plan.md`); to be run by the continuing team |
| G2 Stories are combined | At least 2 questions join two or more datasets | Met: 8 combined questions |
| G3 Every number is traceable and correct | Source named on every chart; computed rates match published ones | Met: Story 1 matches Statistics Canada exactly |
| G4 Pages are fast | Website page under 3 s | Met: median under 0.1 s with 10 visitors at once |
| G5 Refresh is repeatable | One command rebuilds the data | Met: `etl/scheduled_refresh.py` |
| G6 Free to run | $0 hosting | Met: University of Windsor servers |
| G7 Accessible on any device | No sideways scrolling on phones; no accessibility violations | Met: 0 violations (WCAG 2.1 AA), 8 pages |
| G8 Dashboards are easy to read | Every tab fits one screen | Met: all 38 tabs |

# 8 Challenges Faced

Table: Challenges and How They Were Resolved

| Challenge | Effect | Resolution |
|---|---|---|
| Free cloud hosting unavailable | Oracle Cloud sign-up was rejected; Render's free database expires after 30 days | Moved to the University of Windsor's PostgreSQL, Superset and virtual machine ($0) |
| Laptops cannot reach the university database | Data could not be loaded directly | Export one transactional SQL package and load it from whva |
| University Superset blocks embedding and requires a login | Dashboards could not be shown inside the website | Link mode: each story page opens its dashboard; embedding requested from the administrator |
| Two Superset versions (3.1 and 6) | Charts rendered differently; Story 4's bars were squeezed on Superset 6 | One compatibility module; zoom slider and empty axis margins removed (D60) |
| Different scopes and revisions in CMHC tables | The same measure showed slightly different values on different charts | Revised figures kept; apartment-only figures where the reference used them; scope stated on every chart |
| Sources change format | A renamed column could load wrong numbers | Schema guard on all 27 files; a changed file stops the run |
| Five files cannot be downloaded by script | Risk of stale data | Documented manual steps; the Story 3 build warns when its manual files are behind |
| Large Census table (5 million rows) | Memory errors during loading | Close other programs and stop Superset during large loads (documented in the setup guide) |
| Four stories read as separate projects | Supervisor feedback at the interim review | Story 5 rebuilt around eight combined questions |
| Dashboards too dense | Scrolling hid charts | Every dashboard split into one-screen tabs |
| Restore test failed on the first try | The university's backup format was newer than our PostgreSQL 16 | Restore test runs in a temporary PostgreSQL 17 container |
| Website blank after a republish | Upload failed with "Permission denied" for the new script and style files | Delete the old upload folder, upload again; added to the deployment notes |
| Coordinating four people in short sprints | Overlapping changes | One branch per task, pull requests, required checks, weekly status notes |

# 9 Help File and Important Information for the Next Team

This section assumes the project continues. It is the short version; the full guides are listed in Section 9.9.

## 9.1 Where Everything Is

- **Repository:** https://github.com/pateldhriti/visual-analytics-internship-project-2 (main branch).
- **Website:** https://whva.cs.uwindsor.ca. **Dashboards:** https://apss.cs.uwindsor.ca. Both need the UWindsor network or the GlobalProtect VPN.
- **University database:** `whva` on psql.cs.uwindsor.ca, schema `warehouse`.

Table: Repository Map

| Folder | Contents |
|---|---|
| `etl/` | Pipeline scripts, dashboard builders (`build_*_dashboard.py`), tests (`test_*.py`) |
| `sql/` | Warehouse schema and each story's views |
| `web/` | React website |
| `api/` | Guest-token API for embedding |
| `docker/` | Local PostgreSQL, Superset and Redis |
| `deploy/` | Server configuration (`deploy/whva/`) and the load test |
| `docs/` | Design, data dictionary, decision log, narratives, guides, reports |
| `data/` | `raw/` (downloads, not in git), `staging/`, `export/` |

## 9.2 Getting Access

1. Ask the project manager or the supervisor to add you as a collaborator on the GitHub repository.
2. Ask the School of Computer Science administrator for SSH and sudo on whva, a database account on `whva` and Alpha access on apss.
3. Ask a current owner to add you as an owner of the six "Windsor Housing" dashboards on apss.

## 9.3 Setting Up a Laptop

Follow `docs/setup_guide.md` (about two hours). In short: install Git, Python 3.12, Node.js 20 or newer and Docker Desktop; clone the repository; create the Python virtual environment; copy `.env.example` to `.env` and fill in the passwords; start Docker Compose; run `etl/fetch_raw_data.py` (and save the five manual files); run `etl/scheduled_refresh.py --no-download`; run `etl/build_all_dashboards.py`; then `npm install` and `npm run dev` in `web/`.

## 9.4 Routine Work

Table: Data Refresh Calendar

| When | What to do |
|---|---|
| Monthly | Run `etl/scheduled_refresh.py` when Statistics Canada adds a month of starts and completions; save the two year-to-date intended-market exports by hand |
| Quarterly | Save CMHC's quarterly starts workbook by hand |
| Each January | Add CMHC's new Rental Market Survey workbooks (Windsor, Canada, comparison cities); extend the survey years in the extracts |
| New Census (2026 Census, from 2027) | New table identifiers and a new schema-guard snapshot; rerun Story 1 and Story 5's income side |
| After any data change | Rebuild the dashboards, export the website figures, then publish to the university servers |

## 9.5 Publishing to the University Servers

1. Export and load the data: `etl/export_for_shared_db.py`, copy the package to whva, load it with `psql` (expect `LOADED` and `cities = 5`).
2. Build the dashboards on apss: `etl/build_all_dashboards.py --env .env.apss`.
3. Build the website in link mode, copy `web/dist` to whva and into `/var/www/whva`, then `sudo chmod -R a+rX /var/www/whva`.
4. Check the website, every dashboard tab and the uptime log.

If `scp` reports "Permission denied", delete the old `~/dist` folder on whva and upload again; otherwise the website will be blank.

## 9.6 Rules the Team Followed

- One branch per body of work, a pull request, and a merge only after the checks pass. Branches are not deleted.
- Never edit a dashboard by hand on Superset: a rebuild overwrites it. Change the builder script and rerun it.
- Change a measure only in its SQL view, then apply the views, rebuild the dashboards and export the website figures.
- Never commit a password. `.env` and `.env.*` are ignored by git.
- Record each design or data decision in `docs/decision_log.md`.

## 9.7 Open Tasks

Table: Open Tasks for the Next Team

| Task | Status and next step |
|---|---|
| User testing (goal G1) | Plan ready in `docs/user_testing_plan.md`; run the six think-aloud sessions and record the results |
| October 2026 construction data | Published by Statistics Canada; run the refresh and publish |
| Embedding and public access on apss | Requested from the administrator; when granted, install the token API and rebuild without `VITE_EMBED_MODE=link` |
| Firewall on whva | Rules prepared and tested (`deploy/whva/nftables-whva.conf`); enable only with the administrator's approval, using the automatic rollback |
| Certificate renewal | The certificate expires on February 1, 2027; confirm the renewed files with IT, then reload nginx |
| Uptime report | Monitoring has run since November 20; produce the availability report with `uptime_check.sh --report` |
| Load test from campus | Repeat the 25- and 50-visitor runs from the campus network to find the real limit |

## 9.8 Known Issues

- The dashboards need a UWindsor login, so visitors outside the university can read the website but cannot explore the dashboards.
- Click-to-filter works only on the zone name column and the zone bar charts in Story 2; clicking a number does nothing.
- CMHC suppresses some small values; they are shown as "not available", never filled in.

## 9.9 Where to Read More

Table: Key Documents

| Document | For |
|---|---|
| `docs/setup_guide.md` | Installing and running the project |
| `docs/architecture.md`, `docs/data_architecture.md` | How the parts and database layers fit together |
| `docs/data_dictionary.md` | Every table and view |
| `etl/README.md` | Each pipeline script, the weekly refresh, the manual files |
| `docs/decision_log.md` | Design and data decisions, with reasons |
| `docs/deploy_university.md`, `docs/production_hardening.md` | Publishing, HTTPS, secrets, backups, firewall, monitoring |
| `docs/design_document.md` | The system design |

# 10 Conclusion and Recommendations for Future Work

## 10.1 Conclusion

The project set out to make housing affordability in Windsor understandable from official data and to show how affordability, the rental market and new supply fit together. It delivered a public website and six interactive dashboards on the University of Windsor's servers, backed by a tested pipeline that loads 27 government files into one warehouse and can be refreshed with one command.

The analysis gives a clear answer. Windsor is the cheapest of the five Ontario cities compared, but not more affordable for the people who rent there: renter incomes are correspondingly lower, rents have risen faster than in any of the comparison cities since 2019, and construction did not keep pace with population growth. Six in ten renter households cannot afford the average two-bedroom today, and on current trends the share grows. The pressure falls hardest on renters with low incomes and on people living alone.

Technically, the main lessons were to define every measure once and build everything else from it; to treat dashboards as code, which made them reproducible across two Superset versions and reviewable like any other change; and to check data before loading it, since the most likely failure of a public-data pipeline is a source changing its format. Working within university infrastructure traded convenience (embedding and direct database access) for zero cost and local control.

## 10.2 Limitations

- Every affordability measure comes from the 2021 Census, whose incomes are for 2020, a pandemic year in which benefits raised many low incomes.
- Renter incomes are available only every five years, so the "Windsor 2030" projection must assume income growth.
- CMHC's survey covers purpose-built rentals only; rented condominiums, basement apartments and rented houses are not included.
- The Census table used has no income detail below the CMA, so affordability cannot be mapped by zone.
- "Homes needed" is an estimate (population growth divided by household size), and completions are not net of demolitions.

## 10.3 Recommendations for Future Work

- **The 2026 Census** (from 2027): rerun Story 1 and Story 5's income side and measure the change since 2021.
- **Yearly incomes from tax data:** Statistics Canada's tax-filer income tables would let the gap between rent growth and income growth be measured every year instead of assumed.
- **The secondary rental market:** add CMHC's secondary-market estimates or asking-rent data where published.
- **Neighbourhood detail:** a custom Census tabulation would allow an affordability map of Windsor.
- **An interactive scenario tool:** let readers choose rent and income growth for "Windsor 2030".
- **Uncertainty on the dashboards:** show CMHC's reliability grades on the charts.
- **Public, embedded dashboards:** with the university's agreement, enable embedding and public read-only access.
- **Alerting:** connect the uptime and refresh alerts to a Teams channel.
- **Accessibility and language:** a full audit of the dashboards and a French version of the website.
- **A template for other cities:** package the pipeline, views and builders so another city can be analysed with a configuration file.

# References

<!-- hanging -->
Apache Software Foundation. (n.d.). *Apache Superset documentation*. Retrieved November 30, 2026, from https://superset.apache.org/docs/intro

Canada Mortgage and Housing Corporation. (2025). *Rental market data tables*. https://www.cmhc-schl.gc.ca/professionals/housing-markets-data-and-research/housing-data/data-tables/rental-market

Docker Inc. (n.d.). *Docker Desktop documentation*. Retrieved November 30, 2026, from https://docs.docker.com/desktop/

Few, S. (2013). *Information dashboard design: Displaying data for at-a-glance monitoring* (2nd ed.). Analytics Press.

GitHub. (n.d.). *GitHub Actions documentation*. Retrieved November 30, 2026, from https://docs.github.com/en/actions

Hodges, J., Jackson, C., & Barth, A. (2012). *HTTP Strict Transport Security (HSTS)* (RFC 6797). Internet Engineering Task Force. https://www.rfc-editor.org/rfc/rfc6797

Meta Open Source. (n.d.). *React documentation*. Retrieved November 30, 2026, from https://react.dev/

Munzner, T. (2014). *Visualization analysis and design*. CRC Press.

NGINX. (n.d.). *nginx documentation*. Retrieved November 30, 2026, from https://nginx.org/en/docs/

PostgreSQL Global Development Group. (n.d.). *PostgreSQL 15 documentation*. Retrieved November 30, 2026, from https://www.postgresql.org/docs/15/

Statistics Canada. (2022a). *Dictionary, Census of Population, 2021*. https://www12.statcan.gc.ca/census-recensement/2021/ref/dict/index-eng.cfm

Statistics Canada. (2022b). *Shelter-cost-to-income ratio by tenure and household income (Table 98-10-0252-01)* [Data table]. https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810025201

Statistics Canada. (2022c). *Census Profile, 2021 Census of Population (98-401-X2021002)* [Data table]. https://www12.statcan.gc.ca/census-recensement/2021/dp-pd/prof/index.cfm

Statistics Canada. (2026). *Canada Mortgage and Housing Corporation, housing starts, under construction and completions (Table 34-10-0154-01)* [Data table]. https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3410015401

Vite. (n.d.). *Vite guide*. Retrieved November 30, 2026, from https://vite.dev/guide/

World Wide Web Consortium. (2018). *Web Content Accessibility Guidelines (WCAG) 2.1*. https://www.w3.org/TR/WCAG21/
<!-- /hanging -->

# Appendix A: Repository and Live Links

Table: Repository and Live Links

| Item | Link |
|---|---|
| Source code repository | https://github.com/pateldhriti/visual-analytics-internship-project-2 |
| Live website (UWindsor network or VPN) | https://whva.cs.uwindsor.ca |
| Live dashboards (UWindsor login) | https://apss.cs.uwindsor.ca |
| Design document | `docs/design_document.md` (also `.docx` and `.pdf`) |
| Deployment procedure | `docs/deploy_university.md`, `docs/production_hardening.md` |
| User and setup guides | `docs/setup_guide.md`; the User Guide (D.4.5) |
| This report's figures | `docs/figures/`, `docs/report_images/` |

# Appendix B: Datasets Used

All 27 source files are official open data. Each is checked by the schema guard before every refresh.

Table: The 27 Source Files

| # | Source file (schema-guard name) | Publisher | Content |
|---|---|---|---|
| 1 | `statcan_shelter_cost` | Statistics Canada | Census 2021 shelter cost by income and tenure (98-10-0252-01) |
| 2 | `statcan_census_profile` | Statistics Canada | Census Profile 2021 (98-401-X2021002) |
| 3 | `statcan_windsor_starts` | CMHC via Statistics Canada | Monthly starts and completions (34-10-0154-01) |
| 4–8 | `cmhc_rms_windsor_2021` to `_2025` | CMHC | Rental Market Survey workbooks for Windsor, 2021–2025 |
| 9–15 | `cmhc_rms_canada_2019` to `_2025` | CMHC | Rental Market Survey, Canada, 2019–2025 |
| 16 | `cmhc_windsor_intended_market` | CMHC portal export | Yearly starts by intended market |
| 17 | `cmhc_windsor_starts_market_ytd` | CMHC portal export | Starts by intended market, year to date |
| 18 | `cmhc_windsor_completions_market_ytd` | CMHC portal export | Completions by intended market, year to date |
| 19 | `cmhc_quarterly_starts` | CMHC | Quarterly starts, completions and units under construction (Ontario and Canada) |
| 20 | `statcan_rent_history` | CMHC via Statistics Canada | Average rents by CMA (34-10-0133-01) |
| 21 | `statcan_vacancy_history` | CMHC via Statistics Canada | Vacancy rates by CMA (34-10-0130-01) |
| 22 | `statcan_housing_by_age` | Statistics Canada | Housing indicators by age of maintainer (98-10-0241-01) |
| 23–27 | `cmhc_peer_rms_<city>_2025` | CMHC | 2025 Rental Market Survey workbooks for Windsor, London, Hamilton, St. Catharines-Niagara and Kitchener-Cambridge-Waterloo |

# Appendix C: Comments in the Source Code

All source code is commented. Every Python module begins with a docstring that says what the script does, why, and how to run it; functions with non-obvious logic have their own docstrings; SQL view files explain each view's measure and scope; and the React components start with a comment describing what they show. The following is the start of the schema guard (`etl/schema_guard.py`):

```
"""
Schema guard: check that every raw source file still has the columns the
extract scripts were written for, before the pipeline reads it.

StatCan and CMHC occasionally rename, add or drop columns, or move a
table to another sheet. The extract scripts read fixed column names and
fixed header rows, so a change like that would either crash halfway
through a refresh or, worse, load the wrong numbers. This guard compares
each file's structure with a saved snapshot (etl/configs/source_schemas.json)
and stops with a clear report if anything differs.
"""
```

# Appendix D: Team Contributions

Table: Contributions by Team Member

| Member | Main contributions | Commits (excluding merges) |
|---|---|---|
| Dhritiben Patel | Project management and status notes; Story 1 and Story 5 analysis, views and dashboards; website design; migration to the university servers (data load, apss build, whva website, backup and monitoring); design document and final report | 105 |
| Charmiben Patel | Website and secure dashboard embedding; Executive Overview and Story 3; accessibility and phone checks; publishing the website on whva; presentation | 46 |
| Pavan Rella | Story 4 with its ten-year comparison; filter standards; KPI consistency checks; Superset performance tuning | 37 |
| Romit Patel | Data pipeline and weekly refresh with the schema guard; Story 2 and its dashboard; data quality report | 35 |

*Note.* Commit counts from the repository's main branch on November 30, 2026. Merges of pull requests are not counted.

# Appendix E: Summary of Key Decisions

Table: Selected Entries From the Decision Log

| ID | Date (2026) | Decision |
|---|---|---|
| D1–D3 | October 7 | Apache Superset, PostgreSQL and React |
| D6 | October 9 | Star schema for the warehouse |
| D15 | October 22 | Automated checks required before merging |
| D17 | October 29 | Filter standards for every dashboard |
| D21, D32 | November 4–6 | Story 5 rebuilt around combined questions |
| D36 | November 11 | Ten years of rent and vacancy for all five cities |
| D37 | November 11 | Every dashboard split into one-screen tabs |
| D40 | November 12 | Dashboards build on Superset 3.1 and 6 |
| D45 | November 12 | No hand-typed numbers on the website |
| D46 | November 12 | Move to the university's services |
| D48 | November 13 | Hardening for the university servers |
| D51 | November 18 | Website live on whva in link mode |
| D52 | November 19 | "Windsor 2030" scenarios |
| D58 | November 19 | Every tab fits one screen; every filter tried on every tab |
| D60 | November 20 | Horizontal bar charts readable on Superset 6 |
