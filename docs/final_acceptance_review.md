# Final Acceptance Review and Code-Freeze Sign-off

**Sprint:** Finalization, Submission & PP (Jira board, November 26 to December 3, 2026)
**Reviewed by:** Dhritiben Patel (Project Manager), December 1, 2026
**For:** Dr. Andreas Maniatis (Supervisor) and the team

This review checks every item in the final sprint against what can be seen in the repository, the deck and the team's shared folder, not only against its status on the board. An item is **Accepted** when its evidence is there, **Open** when work is still to do, and **Not verifiable** when it cannot be shown in a file (for example a rehearsal). The code freeze is checked against the merge history of `main`.

## 1. Summary

| | Items |
|---|---|
| Accepted | 16 |
| Accepted with a note | 4 |
| Open | 2 |
| Not verifiable from files (accepted on the owner's word) | 2 |
| **Team items in the sprint** | **24** |

**Open items that block a clean handover:**

1. **Hosting and access handover (Section 4).** The supervisor has write access to the repository but is not an admin. The whva server account and the apss dashboard ownership are still with the team.
2. **Demo rehearsal and presentation machine check (SCRUM1-195 and 196).** These need the presentation machine and the VPN. On the VPN, also re-record the fallback video (SCRUM1-191).

## 2. Sprint items

| Key | Item | Owner | Board | Evidence | Review |
|---|---|---|---|---|---|
| SCRUM1-173 | Reproducibility test (fresh clone, Docker build, compare dashboards) | Dhritiben | Done | [reproducibility_test.md](reproducibility_test.md) (PR #157): a fresh clone rebuilt all six dashboards, matching the reference value for value apart from October 2026, which Statistics Canada published after the last refresh. One download bug found and fixed | Accepted with a note: compared with the team's reference install, because the university servers were off the VPN that day. Rerun against apss with `deploy/compare_installs.py` |
| SCRUM1-174 | Final report editing and submission | Dhritiben | Done | `docs/Group1_Project_Report_S26.pdf` (67 pages, PRs #155 and #160): cross-references, 30 figures and 26 tables checked; report and documents submitted December 1 | Accepted (submitted December 1) |
| SCRUM1-175 | Slides: introduction and project management | Dhritiben | Done | Goals and sprint-process slides with speaker notes, in the deck and in [presentation_outline.md](presentation_outline.md) (PR #156) | Accepted |
| SCRUM1-176 | Final acceptance review and code-freeze sign-off | Dhritiben | Done | This document | Accepted on merge |
| SCRUM1-177 | Final demo preparation script | Dhritiben | Done | [demo_script.md](demo_script.md) (PR #148) | Accepted |
| SCRUM1-178 | Supervisor review documents | Dhritiben | Done | Report, slides, [architecture.md](architecture.md), [load_test_results.md](load_test_results.md), [demo_script.md](demo_script.md), this checklist | Accepted with a note: confirm the deck has been shared with the supervisor (it is private until shared) |
| SCRUM1-179 | Code release: `v1.0` tag and release notes | Romit | Done | [release_notes_v1.0.md](release_notes_v1.0.md) (PR #162); tag `v1.0` and the GitHub release, with the final report attached and the source code as `.zip` and `.tar.gz` | Accepted (completed December 1) |
| SCRUM1-180 | Final report: formatting and references | Romit | Done | Times New Roman 12, single-spaced, justified, APA references with in-text citations | Accepted |
| SCRUM1-181 | Final edits: pipeline sections | Romit | Done | Report sections 4 and 6; every row count rechecked against the database, and the pull-request count corrected from 154 to 144 (PR #160) | Accepted |
| SCRUM1-182 | Slides: data pipeline and validation | Romit | Done | Deck slide 6 and outline | Accepted |
| SCRUM1-183 | Final submission package verification | Romit | Done | The `v1.0` package holds only what is in git: no `.env` secrets, raw downloads, `node_modules` or build output. The report and design document PDFs open, and the datasets and scripts are documented in the setup guide and the release notes | Accepted (completed December 1) |
| SCRUM1-184 | Final presentation rehearsal support | Romit | Done | A rehearsal leaves no file | Not verifiable |
| SCRUM1-185 | Dashboard freeze and fallback exports | Pavan | Done | Freeze held: no dashboard builder or view changed after PR #150 (November 20). Fallback PDFs (one per dashboard and one of all 38 tabs, with bookmarks) in `dashboard_fallback_pdfs_2026-12-01`, and the tab screenshots in `dashboard_screenshots_2026-12-01`, in the team's folder | Accepted |
| SCRUM1-186 | Slides: dashboards and findings | Pavan | Done | Deck slides 7–12 | Accepted |
| SCRUM1-187 | Final edits: analysis sections | Pavan | Done | Report section 7 | Accepted |
| SCRUM1-188 | Q&A question bank | Pavan | Done | [qa_question_bank.md](qa_question_bank.md): 20 questions with agreed answers and speakers, figures rechecked against the views (PR #164) | Accepted |
| SCRUM1-189 | Final dashboard validation | Pavan | Done | All 38 tabs load without errors in the reproducibility test | Accepted |
| SCRUM1-190 | Presentation and Q&A rehearsal | Pavan | Done | A rehearsal leaves no file | Not verifiable |
| SCRUM1-191 | Final website, demo and fallback video | Charmiben | Done | `demo_backup.webm` (3 min 35 s, November 20) with `chapters.txt`, in the team's `demo_recording` folder. It predates the Superset 6 bar-chart fix (#150), so its bar charts look squeezed | Accepted with a note: re-record on the VPN with `deploy/record_demo.js` before the presentation |
| SCRUM1-192 | Final slide design | Charmiben | Done | One shared design across all 19 slides; dashboard count (six) and the 2020-income limitation made consistent with the report (PR #165) | Accepted |
| SCRUM1-193 | Website final content check | Charmiben | To Do | The production build checked on December 1: all 8 pages load without errors, 23 internal links work, every number comes from the warehouse (a re-export changed nothing). Not checkable off the VPN: the 5 links to apss; Statistics Canada and Wikimedia refuse automated checks | Accepted with a note: click the apss and Statistics Canada links once on the VPN. The site has no favicon (a harmless 404), left for after the freeze |
| SCRUM1-194 | Final edits: implementation sections | Charmiben | To Do | Report sections 6.5 to 6.8 checked against `deploy/whva/` and the deployment documents: backup times, retention, uptime check, certificate, TLS, firewall and data package all match | Accepted |
| SCRUM1-195 | Final demo rehearsal | Charmiben | To Do | | **Open** |
| SCRUM1-196 | Presentation machine and files check | Charmiben | To Do | | **Open** |
| SCRUM1-197 | Week 8 sprint meeting | Supervisor | To Do | | Supervisor's item |
| SCRUM1-198 | User guide review and feedback | Supervisor | To Do | | Supervisor's item |
| SCRUM1-199 | Deployment documentation review | Supervisor | To Do | | Supervisor's item |
| SCRUM1-200 | Final report documentation review | Supervisor | To Do | | Supervisor's item |

The counts in Section 1 cover the 24 team items (SCRUM1-173 to 196), with SCRUM1-176 counted as accepted. The supervisor's four review items are listed for completeness.

## 3. Code freeze (November 27, 2026)

The rule: after November 27, `main` takes only documentation and fixes that do not change the dashboards, the data or the website.

| Merged | Pull request | Files | Within the freeze rule |
|---|---|---|---|
| November 26 | #153, #154 Supervisor card on the website | 6 files in `web/` | Before the freeze |
| November 30 | #155 Final project report | 20 files in `docs/` | Yes: documentation only |
| December 1 | #156 Goals and sprint-process slides | 1 file in `docs/` | Yes: documentation only |
| December 1 | #157 Reproducibility test | `etl/fetch_raw_data.py` and its test, two read-only tools in `deploy/`, `docs/` | **Exception, recorded here.** The test found that CMHC removed two download links, and the download script stopped at the first one. The fix keeps it going and names the page to save the file from by hand. It changes no data, view, dashboard or website file |
| December 1 | #158 This review | `docs/` | Yes: documentation only |
| December 1 | #159 8-page design document | `docs/`, `README.md` | Yes: documentation only |
| December 1 | #160 Report: pipeline sections rechecked | `docs/` | Yes: documentation only |
| December 1 | #161 Presentation outline: pull-request count | `docs/` | Yes: documentation only |
| December 1 | #162 Release notes; tag `v1.0` | `docs/`, `README.md` | Yes: documentation only |

**Sign-off:** apart from the recorded exception, no code reached `main` after the freeze. The dashboards and the website are the versions merged by November 26.

**Data after the freeze:** the reproducibility test showed that Statistics Canada has published October 2026 construction figures. The live dashboards show construction to September 2026. Loading the new month is a normal refresh. It was held back for the freeze; the team can run it after the presentation.

**Still to check after the freeze:** the website build with the supervisor card (#153, #154) has to be on whva. The last copy to the server failed with "Permission denied" and was being redone. Open https://whva.cs.uwindsor.ca on the VPN and check that the Home page shows the supervisor card.

## 4. Handover to the supervisor

| What | Now | To do |
|---|---|---|
| GitHub repository | Supervisor (`AManiati`) has **write** access; Dhritiben is the only admin | Make the supervisor an admin, so the repository can be kept after the team leaves |
| Website server (whva.cs.uwindsor.ca) | Runs under a team member's university account | Ask the department's system administrator to add the supervisor, or to move the site to an account the supervisor controls |
| Dashboards on apss | The six "Windsor Housing" dashboards are owned by the team | Add the supervisor as an owner of each (Superset: dashboard, Edit properties, Owners) |
| Database `whva` on psql.cs.uwindsor.ca | Team login | Ask the administrator to grant the supervisor access, or to transfer it |
| Secrets (`.env`, `.env.apss`) | On team laptops only, never in git | Hand over in person or through the administrator; never by email or chat |
| Documentation for the next team | [setup_guide.md](setup_guide.md), [deploy_university.md](deploy_university.md), report section 9 | Done |

## 5. Definition of Done for the sprint

| Condition | Status |
|---|---|
| Tested and validated | Met: CI on every pull request; the reproducibility test on a fresh clone; restore and load tests (November 20) |
| Final documentation and presentation ready | Met: report and documents submitted December 1; deck and Q&A bank ready |
| Demonstration rehearsed with fallback options | Fallback video ready; the final rehearsal (SCRUM1-195) is still open |
| Code and deliverables ready for submission and handover | Code released as `v1.0` with release notes. Open: the access handover |

The sprint can close once the two open items in Section 2, and the handover in Section 4, are done.

## Updates

- **December 1, 2026:**
  - The `v1.0` tag, the release notes and the GitHub release were created, so SCRUM1-179 and SCRUM1-183 are now accepted.
  - The report's pipeline sections were rechecked (PR #160).
  - The Q&A bank was written (#164) and the fallback PDFs exported.
  - The website content and implementation sections were checked, and the slide wording made consistent (#165).
  - The final report and documents were submitted.
