# Reproducibility Test: Fresh Clone to Running Dashboards

**Date:** December 1, 2026 · **Run by:** Dhritiben Patel · **Jira:** SCRUM1-173 · **Commit tested:** `d0a8334` (`main` after PR #155)

**Question:** can someone with only the repository and [setup_guide.md](setup_guide.md) rebuild the project, and do they get the same dashboards as the running install?

**Answer: yes.** A fresh clone, built with Docker by following the setup guide, produced the same six dashboards with the same 38 tabs, 109 charts and 9 filters. They showed the same data as the reference install, apart from one month of new data that Statistics Canada had published since the reference install's last refresh (Section 4). The test found one bug, in the download script, which is fixed in the same pull request as this report.

## 1. Method

| Step | What was done |
|---|---|
| Clean environment | A new folder outside the project, a new Python virtual environment, a new `.env` with newly generated passwords and keys, and new Docker containers and volumes. Nothing was shared with the team's install except the five files the guide says to save by hand |
| Build | Setup guide steps 2 to 9, in order, as written |
| Reference | The team's development install: the same data and dashboards that were exported to the university servers. The university servers themselves (apss and whva) could not be reached that day, because the test machine was off the VPN |
| Comparison | `deploy/compare_installs.py` and `deploy/capture_dashboards.js` (added by this test, Section 5), run on both installs |

The two installs could not run at the same time, because the machine had less than 3 GB of free memory, so they were compared one after the other:

1. Snapshot the reference install.
2. Stop it (containers only, keeping its data volumes).
3. Build the fresh clone and snapshot it.
4. Stop the fresh clone and restart the reference install.
5. Snapshot the reference again. The restart left it unchanged.

## 2. Build steps and results

| Setup guide step | Result | Time |
|---|---|---|
| 2. Clone, Python environment, `pip install -r requirements.txt` | Passed | about 3 min |
| 3. `.env` from `.env.example` | Passed. `POSTGRES_PORT` was set to 55432, because another program was using 5432 (see Issue 3) | 1 min |
| 4. `docker compose up -d` | Passed: PostgreSQL, Superset and Redis healthy | about 1 min |
| 5. `fetch_raw_data.py` | **Failed, then fixed** (Issue 1). 20 of the 22 downloadable files came straight from Statistics Canada and CMHC. The 5 hand-saved files and 2 CMHC files with broken links were copied from the team's folder | about 2 min |
| 5. Schema guard | Passed: "27 source files match the saved snapshot" | under 1 min |
| 6. `scheduled_refresh.py --no-download` | Passed: "Scheduled refresh finished" | 2 min 40 s |
| 7. `build_all_dashboards.py` | **First run stopped** at Story 2 with a login error (Issue 2). The second run passed: "All dashboards built" | 2 min 9 s |
| 9. `pytest etl api` | Passed: **224 passed**, run against the fresh database | 12 s |

The build took about 15 minutes of machine time, not counting the manual downloads. Step 8 (the website) was not part of this test: it reads the same views, and its build runs in CI on every pull request.

## 3. Issues found

| # | Issue | Effect | Fix |
|---|---|---|---|
| 1 | CMHC removed the direct links to the 2019 and 2020 Canada rental market workbooks (`rmr-canada-2019-en.xlsx`, `rmr-canada-2020-en.xlsx`). Both return 404; the 2021–2025 links still work. The team's copies were downloaded on November 19, so the change is recent | `fetch_raw_data.py` **stopped at the first broken link** with a traceback. The files listed after it were never tried, and the user was not told what to do | **Fixed in this pull request.** A failed download now prints `FAILED`, the script carries on with the other files, and the final list gives CMHC's data-tables page to save the file from by hand. Two new tests cover this, and the setup guide explains it |
| 2 | The first `build_all_dashboards.py` run stopped at Story 2: "Could not log in to http://localhost:8088". The Overview and Story 1 had been built | The build stopped partway | Rerunning the same command built all six dashboards. Eight more logins in a row all worked, and Superset's log showed no restart or out-of-memory event, so the cause is likely a short-lived login limit while the new Superset was busy. The builders are safe to rerun; the setup guide's troubleshooting table now says so |
| 3 | Port 5432 was already taken by another program's database | `docker compose up` stopped: "ports are not available" | No code change: set `POSTGRES_PORT` in `.env` (an existing setting). Added to the setup guide's troubleshooting table |

**Note on running two installs on one machine:** Docker Compose names volumes after the folder, and both installs keep their compose file in a folder named `docker`. To keep a second install separate, start it with a project name, for example `docker compose -p windsor_test up -d`.

## 4. Comparison results

| Compared | Result |
|---|---|
| Story 1 tables (`public`, 4) | 4 of 4 identical, every value |
| Warehouse dimension tables, fact tables and views (`warehouse`, 17 tables and 59 views) | 64 of 76 identical as stored. Five more are identical in every value: they differ only in `fact_id`, a row number the loader assigns in reading order. The last 7 are the Story 3 construction table and the six views built on it (see below) |
| Dashboards | 6 of 6, with the same names, tabs (38), filters (9) and chart types |
| Chart data in the browser (every tab of every dashboard opened, and the data each chart received recorded) | 97 of 106 charts identical. The other 9 are all Story 3, for the reason below. No chart showed an error in either install |

**Why Story 3 differs: newer source data, not a different build.** Statistics Canada table 34-10-0154 (monthly housing starts and completions) has added **October 2026** since the reference install was last refreshed. The fresh clone downloaded it, so its Story 3 runs to October:

- **January 2016 to September 2026:** 1,935 rows in each install, identical value for value.
- **October 2026:** only in the fresh clone, 15 rows (494 starts, 132 completions, 2,968 units under construction).

Story 3's chart titles follow the latest month, so eight of them read "Jan-Oct 2026" in the fresh clone and "Jan-Sep 2026" in the reference install.

**Conclusion:** given the same source files, the build reproduces the warehouse, the dashboards and every chart exactly. A refresh picks up new data, as it is designed to.

**For the team:** the live dashboards on apss show construction to September 2026. October 2026 is now available. Loading it is a normal refresh (`scheduled_refresh.py`, then rebuild the dashboards and publish, as in [deploy_university.md](deploy_university.md)). It was not done here because of the November 27 code freeze.

## 5. Rerunning the comparison (for example against the university servers)

```powershell
cd etl
..\.venv\Scripts\python.exe ..\deploy\compare_installs.py snapshot ..\.env      ..\cmp\local
..\.venv\Scripts\python.exe ..\deploy\compare_installs.py snapshot ..\.env.apss ..\cmp\apss --no-db
node ..\deploy\capture_dashboards.js ..\.env      ..\cmp\local
node ..\deploy\capture_dashboards.js ..\.env.apss ..\cmp\apss
..\.venv\Scripts\python.exe ..\deploy\compare_installs.py compare ..\cmp\local ..\cmp\apss
```

- **What they do:** both tools only read; they change nothing on either server.
- **Database check:** `--no-db` skips it for apss, whose database (whva) is reached differently.
- **Browser check:** needs Node with `playwright-core` and Chrome, like `deploy/record_demo.js`.
- **Names on apss:** dashboard and chart names there carry the "Windsor Housing | " prefix, which the comparison ignores.
- **Screenshots:** `capture_dashboards.js` also saves a screenshot of every tab. The set from this test is in the team's folder, `Visual Analystics\dashboard_screenshots_2026-12-01\` (38 images), and can be used as fallback images in the presentation.
