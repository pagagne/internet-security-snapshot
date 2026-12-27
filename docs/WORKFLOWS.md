# The study's workflows (updated 27 Dec 2026)

Written 27 Oct 2026 at the author's request, from the explanation given that day; every workflow
was tested the same evening (`exploratory/docs/WORKFLOW_REVIEW_2026-10-27.md`). The <!-- date:workflows-doc -->17 Dec<!-- /date --> workflow review
(schedule item `workflows-doc`) adds failure handling and the lock list for decision item 22.

A workflow is a script GitHub runs for the study on its own computers: on a timer, when
something changes, or when the author or Claude starts it by hand. There are sixteen, in
`.github/workflows/`. All times are UTC.

**Run buttons (author's decision, 29 Oct 2026).** Workflows that work only inside the repository
(or with the author's own Drive) have a **Run workflow** button on the Actions page; clicking it
opens a box whose first line says what the workflow does. Workflows that contact anything
outside (data sources, SANS, Google BigQuery) have **no button**, so a stray click can never send
the study's traffic to a source: they run on their timer, or are started through GitHub's API
by the Schedule workflow (dry runs) or by Claude (probes). A test keeps it that way. When each may
be run by hand after the pilot: `docs/SOP_MANUAL_RUNS.md`.

| With a Run button | API only (no button) |
|---|---|
| Checks, Privacy scan, Schedule, Rebuild check, Diagrams, Backup, Manual publish, Landing snapshot, Website, Publish results (the author only) | Quarterly pull, Research probe, Honeypot capture, GreyNoise collection, BigQuery check, Feed screen, Source watch |

## At a glance

| Workflow (section) | File | Starts | Can change | Secrets | Tested |
|---|---|---|---|---|---|
| 1. Quarterly pull | `quarterly-pull.yml` | 06:00 on 1 Jan/Apr/Jul/Oct (provisional) and 1 Feb/May/Aug/Nov (final); Schedule (dry runs); no button. Collects and scores inside the pinned container (`tools/in-container.sh`), from the 15 Dec 2026 full dry run; after a provisional run it starts the X12 release count (research task x12_evidence; 23 Dec 2026) | repository (tags, run-reports) | NVD, Cloudflare, SEC user agent, ransomware.live, VulnCheck, Shadowserver key and secret (from its issue), Drive | 27 Oct, run 40583009106 |
| 2. Rebuild check | `rebuild-check.yml` | 07:17 on the 10th of each month; Run button | run-reports | none | 27 Oct, run 40584529355 |
| 3. Schedule | `schedule.yml` | 15:37, 20:07, 21:23, 22:37 and 23:43 daily (evening trial from 5 Nov); Run button | issues, run-reports, starts other workflows | none | 27 Oct, run 40583012321 |
| 4. Checks | `checks.yml` | every push and pull request; daily 06:17 ET; Run button | nothing (read only) | none | 27 Oct, test push |
| 11. Privacy scan | `privacy.yml` | 21:13 and 23:51 daily; Run button | issues, run-reports | none | 29 Oct |
| 12. Feed screen | `feed-screen.yml` | 08:41 on the 5th of each month; no button | issues (counts only), the private repository | `MANUAL_REPO_TOKEN` | 29 Oct; private since 31 Oct |
| 13. Source watch | `source-watch.yml` | Wednesdays 13:17 UTC (not on pull days); no button | issues, run-reports | none | 30 Oct |
| 14. Manual publish | `manual-publish.yml` | Every change to main that touches a document; after each private sweep; Run button | the private repository pagagne/snapshot-manual (manual only) | `MANUAL_REPO_TOKEN` | 30 Oct |
| 5. Backup | `backup.yml` | 10:17 UTC on the 3rd of each month and every Sunday (weekly from 18 Nov 2026; skipped on the 1st-2nd); Run button | nothing in the repository (writes to Drive) | Drive, `MANUAL_REPO_TOKEN` (reads the private repository) | 27 Oct, run 40583019078 |
| 6. Research probe | `research.yml` | started by Claude through the API; no button | run-reports; the private repository for exploratory tasks | GitHub token, `MANUAL_REPO_TOKEN`, Drive (X25); single tasks only: `CLOUDFLARE_TOKEN`, `RANSOMWARE_LIVE_KEY`, `SEC_USER_AGENT`, `OPENROUTER_API_KEY`, `GREYNOISE_API_KEY`, `SHADOWSERVER_API_KEY` and `SHADOWSERVER_API_SECRET` (task shadowserver_probe) | 27 Oct, run 40583022560 |
| 7. Honeypot capture | `honeypot.yml` | 09:43 on the 2nd of each month; no button | the private repository; run-reports (status line only) | `MANUAL_REPO_TOKEN` | 27 Oct, run 40586462028 |
| 8. GreyNoise collection | `greynoise.yml` | 14:23 on the 2nd of Jan/Apr/Jul/Oct (quarterly); Sundays 14:23 only when the variable `GREYNOISE_WEEKLY` is `on` (GreyNoise agreed 18 Nov 2026; the author switches it on); no button | the private repository; run-reports (status line only) | `GREYNOISE_API_KEY`, `MANUAL_REPO_TOKEN` | built 18 Nov 2026; first quarterly run 2 Jan 2027 |
| 16. Landing snapshot | `landing-snapshot.yml` | Schedule: <!-- date:landing-snapshot-cutover -->23 Nov 2026<!-- /date -->, 1 Jan, 1 Apr, 1 Jul, 1 Oct 2027, 1 Jan 2028; Run button | run-reports (`landing/snapshots/`) | none | 31 Oct |
| 15. Source status | `source-status.yml` | 21:47 UTC daily; no button | run-reports (`landing/`) | `SEC_USER_AGENT`, `VULNCHECK_TOKEN` (keep-alive only, from 17 Nov 2026) | 31 Oct |
| 9. Diagrams | `diagrams.yml` | when a diagram source changes; Run button | nothing (read only) | none | 27 Oct |
| 10. BigQuery check | `bigquery-check.yml` | started by Claude through the API; no button | nothing (read only); signs in to Google Cloud without a key | none (keyless sign-in) | 29 Oct |
| 17. Website | `pages.yml` | changes to the site; after Quarterly pull, Source status, Privacy scan, Rebuild check, Schedule and Publish results; Run button. Runs only while the variable `PAGES_ON` is `on` (switched on by the author 4 Dec 2026) | publishes the site/ folder to GitHub Pages (nothing in the repository) | none | built 19 Nov 2026; live 4 Dec 2026, run 47344604489 |
| 18. Publish results | `publish-results.yml` | Run button only, by the author; rehearsal by default (publishes nothing); first real use 24 Dec 2026 (the flip, moved up by the author), then each quarterly report | README.md, results.md, appendix.md, reports/, figures/ and LANDING_SOURCE.md on main (through a short-lived publish/ branch that must pass the checks first); the private repository (rehearsals) | `MANUAL_REPO_TOKEN` | built 25 Nov 2026; first rehearsal 16 Dec 2026 |

## 1. Quarterly pull: the heart of the study

**When:** 06:00 on 1 January, April, July and October (the provisional run), and again a month
later (the final run). Dry runs (1 and 15 Dec) are started by the Schedule workflow through
GitHub's API. No Run button: it contacts every data source.

**What it does:**

1. Downloads every switched-on free source for the quarter (`config/sources.yaml`): CVE
   records, CISA's exploited list (KEV), Vulnrichment, NVD, EPSS, SEC breach filings,
   Cloudflare Radar, ransomware.live (permission granted 27 Oct; counts only), VulnCheck KEV
   (permission granted 11 Nov; from the 1 Dec dry run), Shadowserver (permission granted 29 Nov
   2026; documented API only, switched on once Shadowserver issues the key) and, for exploratory X20, APNIC Labs
   DNSSEC and RPKI by country (leave granted 1 Nov; raw kept private; the whole quarter once it
   is over, the latest figures before that).
2. Freezes an exact copy with checksums.
3. Moves anything not yet allowed to be published (VulnCheck, once added, until it gives written
   permission) out of the public copy.
4. Counts any refusals from a source's server (HTTP 403 or 429, "server pushback") so the run
   report shows at once if a source starts treating the study's downloads as unwelcome.
5. Writes a data-quality report (with the published-count check against NVD) and the list for
   the author's hand check, including, since 1 Nov 2026, the race list: every flaw first added
   to CISA KEV in the quarter, with its fix date pre-filled.
   Since 19 Nov 2026 the report also checks each source's row count against its history (R9):
   a source with zero rows, or below half its last four quarters' average (scaled by how much
   of the quarter a window-based source covers), opens a **Release hold** issue assigned to the
   author. The run carries on so the hand check can start, but publishing waits until the
   author closes the issue. Until four quarters of history exist only the zero-row rule bites.
6. Since 1 Nov 2026: evaluates the frozen bundle (the registered measures the free sources
   allow) and saves the result to the private repository until the author's review; the private
   rebuild then makes the report page, its charts and its PDF.

**What it produces:** the public bundle (kept on GitHub for 90 days), a tag marking the run, a
run report on the run-reports branch, and the full bundle, including the private part, in the
author's Google Drive folder under `runs/`.

## 2. Rebuild check: proves the numbers can be recomputed

**When:** monthly, and by hand after a pull (Run button).

**What it does:** takes a frozen bundle, builds the study's pinned software environment from
scratch, recomputes everything, and confirms the result matches what was stored. This is the
guarantee that anyone, years later, can reproduce the study's figures. Files kept privately are
skipped. On 27 Oct: "frozen files and recomputed figures match".

## 3. Schedule: the study's calendar, running itself

**When:** five times a day, in the afternoon and evening Eastern time (15:37, 20:07, 21:23,
22:37 and 23:43 UTC, since the 5 Nov 2026 timer move). The primary chat's morning report (07:00 ET; the daily work queue did this until 30 Nov 2026) also
starts it if it has not run that day. Each issue for Claude that needs the primary chat gets the
label `primary-chat` (16 Nov 2026).

**What it does:** reads `docs/schedule/schedule.yaml` and opens a GitHub issue for each item that
falls due, for the author, for Claude, or for a review. On dry-run dates (<!-- date:dry-run -->1 Dec<!-- /date -->, <!-- date:dry-run-full -->15 Dec<!-- /date -->) it starts
the quarterly pull itself. (Until 29 Oct it also ran the daily privacy scan, now its own
workflow: section 10.)

**Watchdog (since 29 Oct, author's decision):** on each run it also checks that the essential
timed workflows actually ran: the quarterly pull, honeypot capture, backup and rebuild check. If
GitHub skipped one (no run ten hours after it was due since 5 Nov 2026, four before; looking back three days), it starts it
once and opens a `watchdog` issue for the author. So the study keeps collecting even if no one,
Claude included, is available (`src/snapshot/watchdog.py`; `docs/SOP_MANUAL_RUNS.md`, section 7).
Since 1 Nov 2026 (author's decision) it also watches the daily Source status check behind the
landing-page banner: if a day's check has not run ten hours after its 21:47 UTC time, the next
Schedule run starts it once, without an issue (only the latest missed day; still one request per
source per day). **Timing (5 Nov 2026, author's decisions):** GitHub had been starting scheduled
runs 4 to 8 hours late, not skipping them, so the watchdog now waits 10 hours instead of 4 before
restarting anything (no second quarterly pull), and the daily timers moved to the evening, where
delays were shorter, for a one-week trial reviewed on 12 Nov.

## 4. Checks: the safety net on every change

**When:** every push to main and every pull request, daily at 06:17 ET (since 27 Dec 2026), and
by hand (Run button, since 29 Oct).

**What it does:** runs all the tests (220 on 16 Nov 2026). They include the test confirming the locked
pre-registration core has not been altered, and checks that the schedule outputs are current,
the diagrams match their sources, and the privacy scan is clean. A second job builds the pinned
container, runs the tests inside it, then runs them again exactly as the Quarterly pull and the
Rebuild check do before collecting (latest files only, no history, mounted into the container).
That last step was added on 27 Dec 2026 (author) after a website test failed this way and would
have stopped the 1 Jan pilot pull; run daily, it gives at least a day's warning before any pull. Since 27 Oct a ruleset requires both jobs to pass before a change lands on main,
with the author (repository admin) able to bypass it.

## 5. Backup: the private copy in Google Drive

**When:** the 3rd of every month, and by hand (Run button).

**What it does:** saves a complete copy of the repository (every branch and all history) as one
file in the author's Drive folder "Snapshot-backup" (since 18 Nov 2026; earlier copies stay in the archive folder "Internet-Security-Snapshot-2027"), under `repository/`. Started
by hand, it also writes a small test file under `tests/` to prove the connection works. Each
quarterly pull backs up its own data separately, as its last step. It also copies The Snapshot
manual, as Markdown, to `manual/`, replacing the previous copy (no PDFs since 31 Oct 2026,
author's decision; the private Appendix C was retired on 29 Nov 2026). Since 12 Nov 2026 its last step is a
**restore test**: it downloads both repository copies back from Drive, verifies them, clones each
and checks that its main branch matches the repository's, so every month proves the backup can
be restored (first run 3 Dec 2026).
**From 18 Nov 2026 (author, risk safeguard R26):** it also runs every Sunday (skipped on the
1st-2nd, pull days), so a lost GitHub account would cost at most a week of private work; after the
restore test it **rebuilds** the study inside the restored copy and runs the full test suite and
the plan checks; and before GitHub's 90-day deletion it saves every run log to Drive (`logs/`)
once the log is 75 days old, and copies any quarterly-pull bundle not already on Drive
(`runs/artifact-<run id>/`). Diagram pictures are rebuilt on every change and not kept.
Setup: `exploratory/docs/BACKUP.md`.

## 6. Research probe: the testing bench

**When:** only when Claude starts it through GitHub's API (no Run button: probes contact
outside sources).

**What it does:** runs one small experiment from a fixed list. Examples: how many flaws a vendor's
site gives fix dates for, how far CISA's list lags other lists, patch adoption from deps.dev, or
resource use. Results go to the run-reports branch under `research/`. This is how a new source is
tried before it joins the study.

## 7. Honeypot capture: attack activity from SANS

**When:** the 2nd of each month; monthly by the author's choice, to keep the load on SANS low. No
Run button (it downloads from SANS).

**What it does:** downloads the SANS Internet Storm Center web-honeypot files (about 1 GB) and
reduces them to counts by attack category and by flaw. It then discards the raw files: no IP
addresses and no attacked URLs are kept. About 40 KB of counts are saved to run-reports under
`data/isc-honeypot/`. This is exploratory context (X14) and never decides a result.

## 8. GreyNoise collection: attack-sensor sightings (exploratory X28)

**When:** the 2nd of January, April, July and October, after the pull (quarterly); and Sundays,
only when the repository variable `GREYNOISE_WEEKLY` is `on` (the author sets it once GreyNoise
agrees to the weekly sweep; asked 18 Nov 2026). No button. **What it does:** quarterly, lists
every GreyNoise tag (each CVE's earliest tag creation date, reported as the "GreyNoise detection
date", not proof of first attack) and looks up each flaw CISA added to its known-exploited list
in the quarter, about 100 requests. Weekly, looks up every CVE with a tag (about 3,300, one a
second), keeps the counts in a private rolling window of six months and records the first week
each flaw showed activity. Counts only, never IP addresses; results in the private repository
(`exploratory/greynoise/`). Credit: "Data provided by GreyNoise" (Research Community Access,
granted 17 Nov 2026). Source: `src/snapshot/collect/greynoise.py`.

## 9. Diagrams: a cross-check for the pictures

**When:** whenever a diagram's Mermaid source changes, and by hand (Run button).

**What it does:** draws the diagram pictures and attaches them to the run as a download for
comparison. It can read the repository but not change it (since 27 Oct). Claude renders and
commits the actual PNGs together with each diagram change.

## 10. BigQuery check: the keyless Google Cloud sign-in

**When:** only when Claude starts it through GitHub's API (added 29 Oct 2026; no Run button:
it contacts Google).

**What it does:** signs in to the author's Google Cloud project **without any stored key**:
GitHub proves to Google that the run comes from this repository (Workload Identity Federation),
and Google returns a pass valid for that run only, for the `snapshot-bq` service account, which
may only run BigQuery queries. It then runs a free dry run against HTTP Archive and one tiny real
query capped at 10 MB. The same sign-in is used by the HTTP Archive and deps.dev work.

## 11. Privacy scan: keeps private things out of the public repository

**When:** twice a day, at 21:13 and 23:51 UTC (16:13 and 18:51 ET; moved to the evening on 5 Nov 2026), and by hand (Run button).
Its own workflow since 29 Oct 2026 at the author's request; before that it was a step inside
Schedule. Checks also runs the same scan on every change.

**What it does:** reads every file on main and on the run-reports branch and looks for anything
that must never be public: keys, tokens and passwords (Google, GitHub, AWS and similar), private
key files, personal email addresses and phone numbers, and figures from sources not yet cleared
for publishing. A short list of public organisational addresses is allowed. If anything turns
up it opens one `privacy` issue for the author and Claude, giving only the kind of finding and
where it is, never the value itself. It scans the current files, not the old history: the
author decided on 27 Oct to leave the history of run-reports as it was (docs/PERMISSIONS.md).

## 12. Feed screen: the monthly net for AI-run attacks

**When:** the 5th of each month at 08:41 UTC (added 29 Oct 2026, author's decision). No Run
button: it reads outside websites.

**What it does:** reads about sixty security feeds listed in `config/feeds.yaml`: vendor
research, governments and CERTs, AI labs and AI-incident databases, news sites for leads, and
sources in seven other languages. It keeps items from the last five weeks that mention both an
AI term and an attack term, and opens one GitHub issue for Claude to sort. Real cases go into
the AI-attack log (X3) for the author's confirmation; nothing is logged automatically.
Exploratory only. Since 31 Oct 2026 (author's decision) everything it finds is private: the
candidates, the report on which feeds answered and the month's spreadsheet
(`exploratory/feed-screen-YYYY-MM.xlsx`: each title a link to the article, the abstract and key
findings as a pop-up note, a "Read one" tab) go to the private repository; the public log and
issue give counts only. After Claude sorts the month, the spreadsheet is rebuilt with the
decisions (`python -m snapshot.feedsheet`).

## 13. Source watch: early warning that a data source changed

**When:** Wednesdays at 13:17 UTC, skipped when that Wednesday is a pull day (added 30 Oct 2026,
author's decision). No Run button: it reads outside websites.

**What it does:** makes one light request to every address the core and companion data come
from, and to every source's terms page (`config/source_watch.yaml`), and compares each with
last week: does it still answer, has it moved, has its format or size changed, has the wording
of its terms changed. Terms pages are kept as dated copies and saved in the Internet Archive
whenever their wording changes. Any change opens one `source-watch` issue for Claude, handled
under `docs/CHANGE_POLICY.md` section 7 (moved: update and log; changed: flag exploratory;
gone: mark broken, never substitute). It reads no data into the study.

## 14. Manual publish: the private manual

**When:** after every change on main that touches a document, and by its Run button (added
30 Oct 2026, author's decision). **What it does:** builds The Snapshot from the public working
documents and copies it, with its pictures, to the author's private repository
`pagagne/snapshot-manual`, where it reads on GitHub: a contents page with one dropdown per part,
one file per part, split further as the manual grows. The manual is part of the report and is
not public before it; nothing is written to this repository. Part III is built from the
exploratory work in the private repository (below), and the AI-attack catalogue and tool
landscape are regenerated there first. It also rebuilds the private **go-live draft**
(`go-live/README.md`, `snapshot.golive`; author's request, 31 Oct 2026): a copy of the public
landing page plus the draft of what goes live with the report (X25 charts, the monthly feed
screens by site host name only), worked on behind the scenes until the author decides.

**The private repository** (author's decision, 31 Oct 2026: "any sweeps that are in addition
to the core sweeps should go into the private manual repo … data, analysis and reports").
`pagagne/snapshot-manual` holds the manual (`docs/`, written only by Manual publish), the
exploratory work (`exploratory/`: the AI-attack log, catalogue and sources, the feed screens and
their spreadsheets, the GitHub and Hugging Face tool sweeps and their charts, the model-release
list, credit groups, the sweep trial) and the raw results of the exploratory runs (`runs/`).
The Feed screen, Honeypot capture and the exploratory Research tasks (ai_lists, ai_tools,
cve_check, honeypot_capture, x3_sources, github_tools, repo_scout, hf_tools, x3_read,
feed_verify, and the later private tasks named in the research workflow's private list, such as
fixdate_wide, fixdate_wayback and registry_probe of 15-16 Nov 2026, greynoise_probe of 17 Nov 2026, ai_trackers of 18 Nov 2026) write there through `tools/private.sh` and print only counts in their public logs.
The core pull, its method research, the source watch and the working documents stay public.
The exploratory files were moved on 31 Oct 2026 by a one-off Private move workflow (run 41218328062; removed afterwards); earlier
versions remain in this repository's history, and erasing that history is the author's
decision. Tests that read the private data skip in a public checkout (`tests/conftest.py`).

## 15. Source status: the landing page's banner

**When:** daily at 21:47 UTC (added 31 Oct 2026, author's decision; moved from 11:23 UTC on 5 Nov 2026). No Run button: it reads
outside websites. **What it does:** makes one light request to each core data source in
`config/coverage.yaml`, reading only the first bytes (Shadowserver is not contacted until its collector
is built, permission granted 29 Nov 2026; VulnCheck needs its token, so its square is checked at each pull, not daily), and draws the README's status banner: green answered, red
error, a dot for a result at the last quarterly pull (ransomware.live and VulnCheck are not contacted daily), outlined awaiting access, with the check time. It saves the banner
and `status.json` on the run-reports branch (`landing/`), so main gets no daily commits. The
README's second picture, the coverage ring, is drawn from the same file by
`python -m snapshot.landing build` and kept current by a test: one slice per kind of data the
study needs, sized 3 per core indicator and 1 per exploratory measure it feeds, coloured only when
a pull or sweep actually collects it. The landing page links the SOP, not the private manual. **Countdown (author's request, 17 Nov 2026):** the same run redraws `landing/countdown-{light,dark}.svg`, shown under the banner: the number of days (UTC) until the next dry run, pilot run or quarterly pull in `docs/schedule/schedule.yaml`, so it moves once a day and needs no clock on the page. **VulnCheck token keep-alive (author's decision, 17 Nov 2026):**
VulnCheck expires any token not used for 30 days, and the study uses its token only at the
quarterly pull, so the run's last step makes one listing request with `VULNCHECK_TOKEN` on the
1st-2nd and 15th-16th of each month (plus one-off calls on 17 and 18 Nov 2026), keeps nothing from
the reply, and writes only "OK" or the error code to the run summary. On other days it makes no
request. If the token has expired the step fails, so the run shows red the same evening; the fix
is a new token in the secret (`docs/SOP_MANUAL_RUNS.md`, section 10).

## 16. Landing snapshot: the page's history

**When:** started by the Schedule workflow at the cutover (<!-- date:cutover -->23 Nov 2026<!-- /date -->), the pilot run (<!-- date:pull-provisional@1 -->1 Jan<!-- /date -->
2027) and each quarterly run (1 Apr, 1 Jul, 1 Oct 2027, 1 Jan 2028), after that day's source
check; also by its Run button (added 31 Oct 2026, author's request). **What it does:** copies the
coverage ring, its settings and the day's banner into run-reports
`landing/snapshots/<date>-<label>/` with a summary, and rebuilds `landing/CHANGES.md`: what
changed since the previous snapshot, a roll-up per year and one for the whole study. Claude
writes up the 2027 roll-up on 4 Jan 2028. The baseline was taken on 31 Oct 2026.

## 17. Website: the public site

**When:** after every change on main to the site files, the site builder, the credits or the
README; after Quarterly pull, Source status, Privacy scan, Rebuild check, Schedule and Publish
results finish; and by its Run button. It runs only while the repository variable `PAGES_ON` is
`on`; the author switched it on at go-live, 4 Dec 2026 (run 47344604489). **What it does:**
rebuilds the run-health page from the run-reports branch (`python -m snapshot.site health`)
and the home page from the README, then publishes the `site/` folder (home, run health, the
Reviewer's Desk and the pilot witness guide) to https://pagagne.github.io/internet-security-snapshot/.
It writes nothing to the repository. Switching it off: set `PAGES_ON` to anything else (step by
step in `docs/WEBSITE.md`).

## 18. Publish results: the one button for every results update

**When:** started by hand only, by the author, from its Run button (author's decisions of 1 and
5 Nov 2026). It has two inputs: which report (for example `switch`, `2026Q4-provisional`,
`2027Q1-provisional`; it must match `review/approvals.yaml`) and a "rehearsal only" box, ticked
by default. **What it does:** builds README.md, results.md, appendix.md, reports/ and figures/
from `config/landing_layout.yaml` and the private evaluations (`snapshot.publish`). It refuses to
publish unless the author's approval for that report is recorded, no release-hold issue is open,
no page says PRACTICE RUN (except at the switch, author, 23 Dec 2026), every draft section has been cleared and the privacy scan is clean. A
rehearsal builds the same pages from the simulated practice results, lists every reason it would
refuse, saves the pages in the private repository (`publish-rehearsal/`) and publishes nothing.
The Website workflow runs after it. **How it saves (24 Dec 2026):** main accepts a commit only
after the required checks "test" and "container" have passed on it (rule set of 27 Oct 2026, which
only admins skip), so the workflow pushes the new pages to a short-lived `publish/` branch with the author's
publishing token (secret `PUBLISH_TOKEN`; checks started by the robot's own token or by hand do
not count), waits for both checks to pass there and only then moves main forward to that commit;
if a check fails, main is unchanged. Report pages may show exploratory figures when labelled
(PRACTICE RUN, or an exploratory part of an approved report; author, 24 Dec 2026). At the switch it also keeps the full landing text as
`LANDING_SOURCE.md`, which every later publish composes from and the block builders keep current
(`snapshot.pages`). **When it is used:** the first rehearsal on 16 Dec 2026, the flip on
24 Dec 2026 (moved up from 30 Dec by the author; the first three presses stopped safely on a
missing privacy marker, a typing slip and the main-branch rule, each fixed the same morning), then
each provisional and final quarterly report, the annual report and the 2028 closing re-run. Checklist: `docs/SOP_MANUAL_RUNS.md`, "Publish results";
the flip step by step: `docs/WEBSITE.md`.

## Reference: triggers, permissions, secrets and last success (checked 17 Dec 2026)

Generated from the workflow files and GitHub's run history on 17 Dec 2026 (schedule item
workflows-doc). A workflow marked "no success since last change" needs a run before it is trusted.

- **Backup to Google Drive** (`backup.yml`): starts on schedule (`17 10 3 * *, 17 10 * * 0`); workflow_dispatch. Permissions: contents: read, actions: read. Secrets: MANUAL_REPO_TOKEN, RCLONE_CONF. Last changed 2026-11-29; last success [2026-12-14](https://github.com/pagagne/internet-security-snapshot/actions/runs/49194744928).
- **BigQuery check** (`bigquery-check.yml`): starts on repository_dispatch. Permissions: contents: write, id-token: write. Secrets: none. Last changed 2026-10-29; last success [2026-10-29](https://github.com/pagagne/internet-security-snapshot/actions/runs/40974189566).
- **Checks** (`checks.yml`): starts on push; pull_request; workflow_dispatch. Permissions: contents: read. Secrets: none. Last changed 2026-11-19; last success [2026-12-17](https://github.com/pagagne/internet-security-snapshot/actions/runs/50078755484).
- **Diagrams** (`diagrams.yml`): starts on push; workflow_dispatch. Permissions: contents: read. Secrets: none. Last changed 2026-10-29; last success [2026-11-19](https://github.com/pagagne/internet-security-snapshot/actions/runs/44617840764).
- **Feed screen** (`feed-screen.yml`): starts on schedule (`41 8 5 * *`); repository_dispatch. Permissions: contents: write, issues: write. Secrets: MANUAL_REPO_TOKEN. Last changed 2026-11-06; last success [2026-12-05](https://github.com/pagagne/internet-security-snapshot/actions/runs/47548055739).
- **GreyNoise collection** (`greynoise.yml`): starts on schedule (`23 14 2 1,4,7,10 *, 23 14 * * 0`); repository_dispatch. Permissions: contents: write. Secrets: GREYNOISE_API_KEY, MANUAL_REPO_TOKEN. Last changed 2026-11-19; last success [2026-12-14](https://github.com/pagagne/internet-security-snapshot/actions/runs/49217260691).
- **Honeypot capture** (`honeypot.yml`): starts on schedule (`43 9 2 * *`); repository_dispatch. Permissions: contents: write. Secrets: MANUAL_REPO_TOKEN. Last changed 2026-11-11; last success [2026-12-03](https://github.com/pagagne/internet-security-snapshot/actions/runs/47101645754).
- **Landing snapshot** (`landing-snapshot.yml`): starts on repository_dispatch; workflow_dispatch. Permissions: contents: write. Secrets: none. Last changed 2026-10-31; last success [2026-11-23](https://github.com/pagagne/internet-security-snapshot/actions/runs/45090653732).
- **Manual publish (private)** (`manual-publish.yml`): starts on push; repository_dispatch; workflow_dispatch. Permissions: contents: read. Secrets: MANUAL_REPO_TOKEN. Last changed 2026-11-29; last success [2026-12-17](https://github.com/pagagne/internet-security-snapshot/actions/runs/50078755325).
- **Website** (`pages.yml`): starts on push; workflow_run; workflow_dispatch. Permissions: contents: read, pages: write, id-token: write. Secrets: none. Last changed 2026-11-19; last success [2026-12-17](https://github.com/pagagne/internet-security-snapshot/actions/runs/49968731484).
- **Privacy scan** (`privacy.yml`): starts on schedule (`13 21 * * *, 51 23 * * *`); workflow_dispatch. Permissions: contents: write, issues: write. Secrets: none. Last changed 2026-11-05; last success [2026-12-17](https://github.com/pagagne/internet-security-snapshot/actions/runs/49968605039).
- **Publish results** (`publish-results.yml`): starts on workflow_dispatch. Permissions: contents: write, issues: read. Secrets: MANUAL_REPO_TOKEN. Last changed 2026-12-02; last success none **(no success since last change)**.
- **Quarterly pull** (`quarterly-pull.yml`): starts on schedule (`0 6 1 1,4,7,10 *, 0 6 1 2,5,8,11 *`); repository_dispatch. Permissions: contents: write, issues: write. Secrets: CLOUDFLARE_TOKEN, MANUAL_REPO_TOKEN, NVD_API_KEY, RANSOMWARE_LIVE_KEY, RCLONE_CONF, SEC_USER_AGENT, SHADOWSERVER_API_KEY, SHADOWSERVER_API_SECRET, VULNCHECK_TOKEN. Last changed 2026-12-03; last success [2026-12-15](https://github.com/pagagne/internet-security-snapshot/actions/runs/49535299683).
- **Rebuild check** (`rebuild-check.yml`): starts on schedule (`17 7 10 * *`); workflow_dispatch. Permissions: contents: write, actions: read. Secrets: none. Last changed 2026-10-29; last success [2026-12-11](https://github.com/pagagne/internet-security-snapshot/actions/runs/48680315482).
- **Research probe** (`research.yml`): starts on repository_dispatch. Permissions: contents: write, actions: read. Secrets: CLOUDFLARE_TOKEN, GREYNOISE_API_KEY, MANUAL_REPO_TOKEN, OPENROUTER_API_KEY, RANSOMWARE_LIVE_KEY, RCLONE_CONF, SEC_USER_AGENT, SHADOWSERVER_API_KEY, SHADOWSERVER_API_SECRET, VULNCHECK_TOKEN. Last changed 2026-12-15; last success [2026-12-16](https://github.com/pagagne/internet-security-snapshot/actions/runs/49866765557).
- **Schedule** (`schedule.yml`): starts on schedule (`37 15 * * *, 7 20 * * *, 23 21 * * *, 37 22 * * *, 43 23 * * *`); workflow_dispatch. Permissions: contents: write, issues: write, actions: write. Secrets: none. Last changed 2026-11-05; last success [2026-12-17](https://github.com/pagagne/internet-security-snapshot/actions/runs/49968463818).
- **Source status** (`source-status.yml`): starts on schedule (`47 21 * * *`); repository_dispatch. Permissions: contents: write. Secrets: SEC_USER_AGENT, VULNCHECK_TOKEN. Last changed 2026-11-17; last success [2026-12-17](https://github.com/pagagne/internet-security-snapshot/actions/runs/49954828506).
- **Source watch** (`source-watch.yml`): starts on schedule (`17 13 * * 3`); repository_dispatch. Permissions: contents: write, issues: write. Secrets: SEC_USER_AGENT. Last changed 2026-11-18; last success [2026-12-16](https://github.com/pagagne/internet-security-snapshot/actions/runs/49913426301).


Only Publish results has never run: it is started by hand, and its rehearsal was run locally on
17 Dec 2026 with the same code on the 15 Dec dry run (every guard refused as it should; private
summary in `publish-rehearsal/`). One rehearsal run in GitHub followed on 23 Dec 2026; the first real
run was the flip on 24 Dec 2026.

## Lock list (decision item 22; adopted 22 Dec 2026)

Adopted in principle on 6 Dec 2026: data workflows, the container and the scoring code are locked
with the core on 29 Dec; support workflows change under a dated change log.

**Locked with the core (a change needs a recorded deviation):**
- Data workflows: Quarterly pull (`quarterly-pull.yml`), Rebuild check (`rebuild-check.yml`), and the
  daily or weekly collectors whose data feed measures: Honeypot capture (`honeypot.yml`) and
  GreyNoise collection (`greynoise.yml`).
- The container and its pinned packages: `Dockerfile`, `requirements.lock`.
- Collectors: `src/snapshot/collect/` (kev, cve, nvd, epss, sec, radar, ransomware, vulncheck,
  apnic, shadowserver, isc_honeypot, greynoise, http).
- Scoring code: `src/snapshot/race.py`, `events.py`, `evaluate.py`, `labels.py`, `t7.py`,
  `autoaccept.py` with `config/ai_credit_auto_accept.yaml`, and `agreement.py`.

**Under a change log (changes allowed, each dated in the log):** Checks, Schedule, Diagrams,
Research probe, Website, Backup, Privacy scan, Manual publish, Publish results, Landing snapshot,
Source watch, Source status, Feed screen, BigQuery check; and the report and page builders
(`reportpage.py`, `reportpdf.py`, `golive.py`, `publish.py`), which present results but do not
compute them.

**Adopted 22 Dec 2026 (author, by card; Claude's recommendation):** the list above, plus what the
22 Dec core-freeze decisions made scored: the cohort rules (`config/cohort_rules.yaml`, with the
narrowed "gateway" keyword), the AI credit term list v1.3 (`config/ai_credit_terms.yaml`), the
root-cause map v1.1 (`config/root_cause_map.yaml`), the SEC incident filter (the strict pass moves
from `src/snapshot/research/sec_cyber_count.py` into the collectors), the release-date fix-date
lookup (N4), and the X3 sweep lists (`config/sweep_queries.yaml`, agreed 20 Dec). Source status
(the landing banner) and Feed screen stay under the change log: neither feeds a scored measure.

## How they depend on each other

Added 29 Oct 2026 at the author's request, as the starting point for the <!-- date:workflows-doc -->17 Dec<!-- /date --> lock list.

```
Claude morning report (07:00 ET, outside GitHub)
   └─ starts Schedule if it missed its daily run
Schedule (5x daily)
   ├─ opens the day's issues
   ├─ 1 and 15 Dec: starts Quarterly pull (dry runs)
   └─ watchdog: restarts a skipped Quarterly pull, Honeypot, Backup or Rebuild check
Quarterly pull (1 Jan/Apr/Jul/Oct provisional, a month later final)
   ├─ reads config/sources.yaml + the source keys (GitHub secrets)
   ├─ writes: tag, run report, 90-day bundle, Drive copy
   └─ its bundle feeds -> Rebuild check (the 10th): recomputes and must match
Checks: the gate on every change; nothing reaches main unless it passes
```

Standing alone (no other workflow depends on them): Feed screen, Source watch, Privacy scan, Backup, Diagrams, Honeypot capture,
Research probe, BigQuery check. Shared by several: the run-reports branch (five workflows write
to it, each retrying if another writes at the same moment), the secrets, and the pinned
Python, actions and packages.

**What each one means to the study.** The author asked (29 Oct) that each workflow's function
be judged by how critical it is to the study; the 14 Dec review confirms or changes this.

| Workflow | Role | If it stopped working |
|---|---|---|
| Quarterly pull | **Core**: collects every quarter's data | No data for that quarter: the study's results stop. |
| Rebuild check | **Core**: proves the figures can be recomputed | Results still produced, but unverified; the reproducibility promise in the plan is broken. |
| Checks | **Core safeguard**: guards the locked plan and every change | Errors and changes to the locked core could reach main unnoticed. |
| Privacy scan | **Core safeguard**: keeps keys, personal details and unpublishable figures out of public view | A leak could stay public unnoticed until the next push (Checks scans every push, but not run-reports). |
| Schedule | **Support**: runs the calendar, the dry runs and the watchdog | Reminders, dry runs and the watchdog stop; the primary chat's morning report restarts it. The quarterly pulls still run on their own timer, but a skipped one would go unnoticed. |
| Backup | **Support**: monthly and weekly private copies in Drive, restore and rebuild tests | One fewer copy; the pull still saves its own data to Drive. |
| Diagrams | **Support**: cross-check of the pictures | None for the results; Checks still verifies the diagrams. |
| Honeypot capture | **Exploratory** (X14) | One exploratory context series pauses; core results unaffected. |
| GreyNoise collection | **Exploratory** (X28) | GreyNoise detection dates and first-seen weeks pause; core results unaffected. |
| Research probe | **Exploratory**: tries sources before they join | New sources can't be tested; core results unaffected. |
| BigQuery check | **Exploratory**: confirms the Google sign-in | The HTTP Archive and deps.dev work can't be checked; core results unaffected. |
| Feed screen | **Exploratory**: widens the AI-attack search (X3) | Fewer AI-attack candidates found that month; core results unaffected. |
| Manual publish | **Support**: the private reading copy of the manual | The private copy goes stale; the Markdown copy in Drive and the public documents are unaffected. |
| Source watch | **Support**: early warning for the core and companion sources | A moved or changed source would be found on pull day instead of weeks earlier; data unaffected. |

The pilot (<!-- date:pull-provisional@1 -->1 Jan<!-- /date --> provisional, <!-- date:pull-final@1 -->1 Feb<!-- /date --> final) needs Schedule -> Quarterly pull -> Rebuild check, with
Checks guarding every change. If any of the other five failed, the pilot would still run.

## How they fit together

Schedule keeps time, and Quarterly pull does the collecting. Rebuild check and Checks confirm
nothing went wrong. Backup and the pull's own backup step keep a private copy in Drive. Research
probe and Honeypot capture feed the exploratory side.

**Not a GitHub workflow:** the primary chat's morning report, a scheduled Claude task at 07:00 ET (it took over this check when the daily work queue was retired, 30 Nov 2026). It
checks that Schedule ran (and starts it once if not), does the due Claude items and messages the
author only when something needs him.

**Also not a workflow:** Dependabot, GitHub's own watchman (switched on 29 Oct). It reads the
study's package list (`requirements.txt`, an exact copy of `requirements.lock`, 61 packages) and
raises an alert if any package gets a known security flaw. It only warns; automatic update
proposals are off, so nothing changes without the author. Turning it on added a tenth entry to the Actions
tab, **Dependency Graph**: GitHub's own built-in job (it has no file in `.github/workflows/`) that
re-reads the package list whenever `requirements.txt` changes; its runs are named "Graph Update:
pip in /". Two repository rules protect main: "protect main" (no deleting or rewriting
history; also on run-reports) and "require checks on main" (the Checks workflow must pass; the
author can bypass it).
