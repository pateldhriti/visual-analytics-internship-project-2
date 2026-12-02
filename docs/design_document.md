# Design Document: Windsor Housing Visual Analytics

**Course:** COMP-8977 Internship/Project-2, Fall 2026 · **Team 1:** Dhritiben Patel (Project Manager and Data Analysis Lead), Romit Patel (Data Engineering Lead), Pavan Rella (Analytics and Visualisation Lead), Charmiben Patel (Front-end and Deployment Lead) · **Supervisor:** Dr. Andreas Maniatis · **Course Instructor:** Dr. Prashanth C. Ranga · **Version:** final, 25 November 2026 · **Live (campus or VPN):** website <https://whva.cs.uwindsor.ca>, dashboards <https://apss.cs.uwindsor.ca>

The full technical version, with ERDs and more detail, is `docs/design_document_full.md`.

## 1. Introduction and Context

### 1.1 The problem

Housing affordability in Windsor can't be read from one number. It depends on what households **earn**, what rent **costs**, how easy it is to **find** a place (vacancy) and how many homes are being **built**. These come from different organisations, in different formats, on different schedules:
- **Statistics Canada:** Census incomes and shelter costs, every five years; construction tables, monthly.
- **CMHC:** the Rental Market Survey every October; starts and completions, monthly.

Nobody had put them side by side for Windsor in a form the public can use. We built a free, web-based tool that does, using only official open data.

### 1.2 Scope

| In scope | Out of scope |
|---|---|
| Windsor CMA and its 7 CMHC rental zones; 4 similar Ontario cities (London, Hamilton, Kitchener-Cambridge-Waterloo, St. Catharines-Niagara) | Other provinces in detail; neighbourhood or postal-code data |
| Official open data only: Statistics Canada and CMHC (27 files) | Scraped listings (Kijiji, Facebook Marketplace) |
| Batch refresh when new files are published | Real-time data |
| Descriptive analytics: KPIs, charts, filters, written findings | AI, chatbots, price prediction |
| Public read-only website plus six dashboards | User accounts, editing data from the website |

### 1.3 Link to the user stories

| Story | Question (from the proposal) | Main data |
|---|---|---|
| 1 | Who faces the greatest affordability pressure? | Census 2021 shelter cost by income and tenure (StatCan 98-10-0252-01) |
| 2 | What is happening in Windsor's rental market? | CMHC Rental Market Survey, Windsor, by zone and unit size |
| 3 | Is Windsor building enough housing? | CMHC starts and completions (StatCan 34-10-0154-01) |
| 4 | How does Windsor compare with similar markets? | CMHC Rental Market Survey for all cities; StatCan 2015–2025 rents and vacancy |
| 5 | Combined Analysis: how do affordability, rent and supply fit together? | Joins the data of Stories 1–4, plus Census population and renters by age |

After supervisor feedback, Story 5 was rebuilt so that each of its eight questions can only be answered by joining datasets, and every dashboard tab was made to fit one screen.

## 2. Goals and Non-Goals

### 2.1 Goals and success criteria

| # | Goal | Success criterion | Result |
|---|---|---|---|
| G1 | Visitors can follow each story | 4 of 5 user testers can state each story's finding in one sentence | Sessions planned |
| G2 | Stories are combined | At least 2 questions join two or more datasets | **Met:** 8 combined questions |
| G3 | Every number is traceable and correct | Source named on every chart; computed rates match published ones | **Met:** Story 1 matches Statistics Canada exactly (34.8%, 10.9%) |
| G4 | Pages are fast | Website page under 3 s | **Met:** median under 0.1 s with 10 visitors at once; no errors up to 25 |
| G5 | Refresh is repeatable | One command rebuilds the data | **Met:** `etl/scheduled_refresh.py` |
| G6 | Free to run | $0 hosting | **Met:** University of Windsor servers |
| G7 | Accessible on any device | No sideways scrolling on phones; no accessibility violations | **Met:** 0 violations (WCAG 2.1 AA), 8 pages |
| G8 | Dashboards are easy to read | Every tab fits one screen | **Met:** all 38 tabs |

### 2.2 Non-goals

- No predictions: the 2030 tab shows labelled scenarios with stated assumptions, not forecasts.
- No joins the data doesn't support (for example, the Census has no income by rental zone).
- No login system or admin panel on the website.

## 3. System Architecture

### 3.1 Logical architecture

```mermaid
flowchart TB
    A[Statistics Canada + CMHC<br/>27 files] --> B[Python ETL<br/>check, clean, load]
    B --> C[(PostgreSQL warehouse<br/>tables + 59 views)]
    C --> D[Apache Superset<br/>6 dashboards]
    C --> E[React website<br/>story pages]
    E -. opens .-> D
```

| Part | What it does |
|---|---|
| **Python ETL** | Downloads the files, checks each one against its saved structure (and stops if a file changed), reshapes the data to one value per row, checks totals, and loads the warehouse |
| **PostgreSQL warehouse** | Stores the data in a star schema and defines every measure once, in 59 SQL views |
| **Apache Superset** | Six interactive dashboards (an Overview plus one per story), built by Python scripts through Superset's API, never by hand |
| **React website** | The public story site: each story's question, explanation, key figures and charts, with a link to its dashboard. Its numbers are exported from the same views, so the website and dashboards always agree. |

### 3.2 Physical architecture

| | Development (team laptops) | Production (University of Windsor) |
|---|---|---|
| Database | PostgreSQL 16 in Docker | PostgreSQL 15, database `whva` on psql.cs.uwindsor.ca |
| Dashboards | Superset 3.1 in Docker | Superset 6 at apss.cs.uwindsor.ca (UWindsor login) |
| Website | Vite development server | whva.cs.uwindsor.ca, nginx with HTTPS |
| Operations | - | Nightly database backup, uptime check every 5 minutes, firewall |

Laptops can't connect to the university database, so the data is exported as one SQL package, copied to the whva server and loaded there. The website links to the dashboards instead of embedding them, because the university's Superset requires a login.

## 4. Data Model

The warehouse is a **star schema** with 8 dimension tables (geography, period, tenure, income band, household type, zone, unit size, dwelling type) and 9 fact tables:

| Fact table | One row is… | Story |
|---|---|---|
| `fact_shelter_cost` | Households for one income band × tenure × household type × share of income spent on shelter | 1, 5 |
| `fact_census_profile` | One Census figure (population, households…) for a city | 3–5 |
| `fact_rental_market` | One rent, vacancy, stock or turnover value for a zone × unit size × year | 2 |
| `fact_rental_market_comparison` | One rental measure for a city × unit size × year | 4 |
| `fact_cma_canada` | One city's apartment vacancy or 2-bedroom rent for a year | 2, 4 |
| `fact_windsor_starts_completions` | Homes started or completed in one month × dwelling type | 3 |
| `fact_windsor_intended_market` | Homes started or completed for rental, ownership, condo or co-op | 3 |
| `fact_starts_completions` | Ontario and Canada starts (context only) | Overview |
| `fact_peer_cma_context` | One figure for Windsor or a comparison city (incomes, population, starts, rents) | 4, 5 |

The first four link to the dimension tables through foreign keys. The city-level facts carry the city code and year directly. **Shared keys (city, year and renter) are what let us combine the stories**, for example renter incomes from Story 1 with rents from Story 2.

**Combining the stories (Story 5).** Each question joins at least two datasets through these shared keys:

| Combined question | Data joined | Key | Result |
|---|---|---|---|
| 1. Can renters afford the average rent? | Renter incomes (Story 1) + rents (Story 2) | City + renter | 61% can't afford the average 2-bedroom ($1,451 needs about $58,000 a year) |
| 2. Affordable, or only cheap? | Incomes and burden (Story 1) + city rents (Story 4) | City | Lowest rent, but a 2-bedroom takes 36% of the median renter's income, the same as Hamilton |
| 3. Did new homes ease the market? | Completions (Story 3) + vacancy and rent (Story 2) | City + year | Vacancy fell to 1.8% in 2022 when few homes were finished, then recovered |
| 4. Building as much as peers? | Starts (Story 3) + comparison cities + households | City + year | 8.4 starts a year per 1,000 households, the fewest of the five |
| 5. Keeping up with population? | Completions + Census population 2016 and 2021 | City | 59% of the homes needed were built, the lowest of the five |
| 6. Can young renters afford it? | Renters by age + Story 1 measure | City + age | 46.5% of renters aged 15–24 are over the 30% line |
| 7. How big is the rental market? | CMHC rental units + Census renter households | City | 44 rental units per 100 renter households, second lowest |
| 8. Windsor 2030 | Rent trends (Story 4) + incomes (Story 1) | City + year | Priced out of a 2-bedroom: 52% → 63% (central scenario) |

**Data flow:**
1. Download the 27 files, unchanged.
2. Check each file's structure; stop and alert if it changed.
3. Extract and reshape each file; check coverage and totals.
4. Load the warehouse and rebuild the 59 views.
5. Rebuild the dashboards and export the website's figures.

## 5. Component Design

**Refresh with a safety check** (`etl/scheduled_refresh.py`):

```
for each source file:
    if its columns, sheets or header rows differ from the saved snapshot:
        write an alert and stop            # nothing is loaded; last good data stays
extract each file -> long format; check every city and year is present, parts add up
load the warehouse in one run; create the 59 views; validate row counts and ranges
```

**Key measures** (each is one SQL view):

| Measure | Formula |
|---|---|
| Shelter-cost burden | households spending 30%+ of income on shelter ÷ all households (Statistics Canada's method) |
| Income needed for a rent | monthly rent × 12 ÷ 0.30 |
| Renters who can't afford a rent | renter households earning less than the income needed (counted across $10,000 income bands) |
| Starts per 1,000 households | yearly starts ÷ (households ÷ 1,000), so cities of different size compare fairly |
| Homes needed for growth | population growth 2016–2021 ÷ average household size |

**Windsor 2030 scenarios:** each city's rent is grown at its own past yearly pace (2015–2020 or 2020–2025), and renter incomes by an assumed 2%, 3% or 4% a year. The share of renters priced out is counted with the formula above. Central case: 52% in 2025 rising to 63% by 2030.

**Dashboards as code:** each `etl/build_*_dashboard.py` script logs in to Superset's API and creates or updates every chart, tab and filter. Re-running is safe, and the same scripts build both Superset versions.

**Operations** (`deploy/whva/`, on the university's whva server):
- **Backup:** every night at 03:30, a copy of the warehouse is saved and checked that it can be read; 14 days are kept.
- **Uptime check:** every 5 minutes the website and dashboards are requested; an alert is written when one goes down and when it is back.
- **Restore test:** the newest backup is restored into a temporary database and its row counts compared with the live one. Result on 20 November: passed, with all 18 tables and 59 views.

## 6. Interface Design

**Website** (React):

| Page | Contents |
|---|---|
| Home | The five questions and "The story in four charts", the key findings drawn by the site |
| Stories 1–5 | Question, plain-language answer, key figures, a chart with its numbers as a table, "About this data", and **Open the dashboard** |
| Methodology, Sources | How each measure is calculated; every government table used |

Every story page uses the same layout: read first, then explore. It has a sidebar menu, works on phones and with a keyboard, and every chart has a data table.

**Dashboards** (Superset): a filter bar on the left, and tabs across the top that each answer one question on one screen. Windsor is always blue and the comparison cities grey.

| Dashboard | Tabs | Filters |
|---|---|---|
| Overview | 2 | - |
| Story 1: Affordability | 4 | Tenure, Household Type |
| Story 2: Rental market | 9 | Zone, Bedroom Type, Dwelling Scope; click a zone to filter |
| Story 3: Supply | 7 | Year |
| Story 4: Comparison | 7 | Years, Peer CMA |
| Story 5: Combined Analysis | 9 | Years |

**Interfaces and protocols:**

| Interface | Protocol | Purpose |
|---|---|---|
| Website | HTTPS (nginx) | Public story pages |
| Dashboards | HTTPS, UWindsor login | Interactive exploration |
| Superset REST API | HTTPS + JSON | Used by the build scripts to create charts and dashboards |
| Database | PostgreSQL | Superset reads the views; nothing writes back |

## 7. Constraints and Security

| Constraint or bottleneck | How we handle it |
|---|---|
| University servers are reachable only on campus or the VPN; dashboards need a login and can't be embedded | The website links to each dashboard; embedding is ready for when the admin allows it |
| Laptops can't reach the university database | Data is loaded from a single SQL package on the whva server |
| Superset 3.1 locally vs 6 at the university | One adapter file adjusts each chart for the version |
| Load limit | No errors up to 25 visitors at once; at 50, pages slowed sharply (far above expected traffic) |
| Data from different years (incomes 2020, rents 2025) | Every figure is labelled with its year and scope |
| CMHC hides unreliable small values | Shown as "not available", never filled in |

| Security area | What is in place |
|---|---|
| Transport | HTTPS only; TLS 1.2+; HSTS and security headers |
| Network | Firewall: only SSH and the website ports open |
| Secrets | Passwords never in git; kept in protected files only the owner can read |
| Access | Dashboards are read-only for viewers; only the four team members can edit |
| Data and recovery | Public data only, no personal information; nightly verified backup, restore tested |

## 8. Design Rationale

| Choice | Why |
|---|---|
| **PostgreSQL** | Handles the 5-million-row Census table; SQL views define each measure once; provided by the university |
| **Star schema** | Shared keys make it possible to combine the stories' data correctly |
| **Python (pandas)** | Reads StatCan CSV and CMHC Excel files; repeatable and tested (224 automated tests) |
| **Apache Superset** | Free, open source and web-based, as the supervisor asked (instead of Power BI or Tableau) |
| **React website** | Charts alone don't explain themselves; each story needs its question and context in words |
| **University servers** | Free, and provide the database, Superset and a web server |
| **No AI or forecasting** | The supervisor stressed trustworthy, traceable data |
