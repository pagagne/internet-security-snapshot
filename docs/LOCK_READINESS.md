# Getting ready to lock: what to finish, what keeps changing, and the first report (updated 29 Dec 2026)

Written 29 Nov 2026 at the author's request, as the pilot approaches: one place that lists what
must be finished before the study locks, what keeps changing after it, what to fix before the
website goes live and the results go public, how every document and copy is kept current, and
what the first report will contain, section by section. Every dated item here is also in
`docs/schedule/schedule.yaml`, so it shows in the study calendar and in the what's-due list.

<a id="contents"></a>
<details open>
<summary><b>Contents</b> (tap to fold)</summary>

- [1. The milestones, in order](#1-the-milestones-in-order)
- [2. To finish before the core freeze (29 Dec)](#2-to-finish-before-the-core-freeze-29-dec)
- [3. To finish before the document lock (17 Feb)](#3-to-finish-before-the-document-lock-17-feb)
- [4. What keeps changing after the locks (living records)](#4-what-keeps-changing-after-the-locks-living-records)
- [5. To fix before the website went live (4 Dec) and the landing page flipped (24 Dec)](#5-to-fix-before-the-website-went-live-4-dec-and-the-landing-page-flipped-24-dec)
- [6. Keeping copies in step](#6-keeping-copies-in-step)
- [7. How every document stays current with the data](#7-how-every-document-stays-current-with-the-data)
- [8. The first report: Q4 2026, the pilot](#8-the-first-report-q4-2026-the-pilot)
- [9. The data flow with dates](#9-the-data-flow-with-dates)

</details>

## 1. The milestones, in order

| Date | What happens | Who |
|---|---|---|
| 30 Nov 2026 | Zenodo archiving switched on (first archive: core-v1.2, 29 Dec): **done** | Author |
| 1 Dec | Dry run of the quarterly pull (October and November data): **done** | GitHub |
| 2 Dec | Pilot-witness applications close: **done** (the dry-run hand check moved to 22 Dec) | Author |
| 3 Dec | Pilot witnesses chosen; quarterly pull moves into the container before the 15 Dec full dry run, which tests it (author, 3 Dec): **done** | Author |
| 4 Dec | Project website and Discussions switched on; project links may be shared: **done** | Author |
| 5 Dec | Pilot witness getting-started call: **done** | Author |
| 15 Dec | Full dry run with every available source: **passed** (every switched-on source collected, no gaps); the witnesses may practise on it | GitHub, Claude |
| 22 Dec | Core-freeze decision session (`docs/CORE_FREEZE_DECISIONS.md`, items 0-29, N1-N4): **done** | Author |
| 24 Dec | Landing page flipped live, with the labelled practice run (Publish results; moved up from 2 Jan by the author on 23 and 24 Dec): **done** | Author |
| 29 Dec | **Core freeze**: release core-v1.2 (scored rules and locked workflows) and the OSF update: **done** (commit dacc6ac; Zenodo DOI 10.5281/zenodo.25761278) | Author |
| 1 Jan 2027 | Pilot pull, Q4 2026 (provisional) | GitHub |
| 2 Jan | Pilot provisional report published with Publish results (report `2026Q4-provisional`) after the author's approval | Author |
| 1 Feb | Pilot final run | GitHub |
| 5 Feb | Pilot witness notes due (one from each witness) | Witnesses |
| 8 Feb | SOP for running workflows by hand adopted | Author |
| 10 Feb | Register cleaned up, every cross-reference checked, lock list ready | Claude |
| 17 Feb | **Document lock**: the reference documents lock; living records stay open | Author |
| 1 Apr / 1 May | First scored quarter, Q1 2027 (provisional / final) | GitHub |

There are two locks. The **core freeze** (29 Dec) fixes the scored rules, the code that computes
them and the data workflows. The **document lock** (17 Feb) fixes the reference documents that
describe how the study runs. After each, a change is possible only as a dated, logged entry under
`docs/CHANGE_POLICY.md`.

[Back to contents](#contents)

## 2. To finish before the core freeze (29 Dec)

**Research decisions: done (22 Dec).** Every item in `docs/CORE_FREEZE_DECISIONS.md` has a recorded
outcome: items 0-14, 16 and 19-29 and N1-N4 decided or confirmed (dates in the record); item 15 left
open to the 15 March review; items 17 (reviewer, by 1 March) and 18 (open discussion) take no
decision at the freeze. Also decided 22 Dec: the X12 security bar, three exploratory measures for
after the lock (`docs/BUILD_OUT.md` item 63), the landing-page clearing (all sections except the
feed screen, which comes back with the 1 Jan preview) and the lock list (`docs/WORKFLOWS.md`).
Built the same day: term list v1.3, cohort rules v1.2 with the baseline re-drawn, root-cause map
v1.1, the SEC filter, fix dates from releases (N4), the "AI in attacks" panel (item 24), the
"What changed" table (item 26), the X3 quarterly questions and N3. Open methods check of 28 Nov (a
never-fixed flaw counts as "no fix"): checked at the 30 Nov review.

**Done ahead of the freeze (22-24 Dec):** the SEC filter's clean live test (22 Dec, second run, no
server errors); attack dates back-filled for every X3 case (23 Dec); the Publish results rehearsal on
GitHub (23 Dec) and the flip itself (24 Dec); November's and December's feed screens sorted
(23 Dec); the release checklist R23 (19 Dec) and the corrections policy R24 (23 Dec), both approved
by the author.

**Done 29 Dec:**

- The freeze itself (author, 29 Dec; done, see `docs/freeze/CORE_V1_2.md`, "Done"): `python tools/freeze_lock.py` records the lock list in
  `prereg/LOCKED.yaml` (baseline core-v1.2), tag core-v1.2, Zenodo archive, and the OSF update from
  `docs/freeze/CORE_V1_2.md`. The Publish results workflow changed on 24 Dec (it saves through the
  required checks with the author's PUBLISH_TOKEN); the lock list takes it as it stands then.

**Moved to the document lock (17 Feb):** the reference documents' wording for the 22 Dec decisions
(HOW_IT_WORKS, EVALUATION_FLOW and HAND_CHECK were updated for items 10 and 11 the same day; the
rest at the register clean-up on 10 Feb), and the baseline-year fix-date checks for the edge picks
the re-draw replaced (January hand-check window).

[Back to contents](#contents)

## 3. To finish before the document lock (17 Feb)

These are the **reference documents** (`docs/DOCUMENT_REGISTER.md`): `OPERATIONS`,
`SOP_MANUAL_RUNS`, `WORKFLOWS`, `SYNC_REVIEW`, `HANDOVER`, `HAND_CHECK`, `PRIVACY`,
`HOW_IT_WORKS`, `EVALUATION_FLOW`, `INDEPENDENT_REVIEW`, the reviewer role and the paused second-checker role,
the project instructions and the fixed sections of the new-chat guide, and this register last.

Before they lock, each must reflect what the pilot taught:

- the pilot witnesses' notes (5 Feb) and the independent review (3-5 Feb);
- the comparison with what was expected (`docs/PILOT_EXPECTATIONS.md`, 3 Feb);
- the evaluation of the registered plan on the pilot (draft 10 Feb, author 17 Feb);
- the AI-credit rule session (8 Feb) and the SOP adoption (8 Feb);
- the manual's build-out (9 Feb) and the register clean-up with every cross-reference (10 Feb).

[Back to contents](#contents)

## 4. What keeps changing after the locks (living records)

These never lock; each has its own rhythm. Section 7 says how each stays current.

| Document or record | Changes when |
|---|---|
| `docs/schedule/schedule.yaml`, the annual plan, the calendar feed, what's due | Any date moves (the plan and feed are rebuilt automatically) |
| Report pages, the website, run health, the landing snapshot | Every pull (provisional and final) through Publish results |
| `docs/PERMISSIONS.md`, `docs/TERMS_OF_USE.md`, `config/sources.yaml` switches | A source answers, or its terms change (watched weekly) |
| `docs/CREDITS.md` | A source is added or its credit wording changes (generated) |
| `docs/EXPLORATORY_MEASURES.md` | An exploratory measure changes (generated) |
| `prereg/DEVIATIONS.md` | A deviation is logged (entries are added, never edited) |
| `docs/INQUIRIES.md`, `docs/BUILD_OUT.md`, `docs/cases/` | News, ideas and decisions, as they come |
| Session logs, correspondence, newsletter reviews, the risk review (private) | Daily, weekly, or with each exchange |
| The manual, "The Snapshot" | Rebuilt from its documents on every change (Checks fails if stale) |

[Back to contents](#contents)

## 5. To fix before the website went live (4 Dec) and the landing page flipped (24 Dec)

Found on 29 Nov:

1. **Volunteer-role copies still showed the old witness dates.** The roles page (Claude artifact)
   was corrected on 29 Nov. The Google Doc "Volunteer Roles" still says 7 December: the Google
   Docs editor is not connected, so the author changes it, or turns that connector on.
   **Done:** the Google Doc was brought up to date once the editor was connected (4-5 Dec).
2. **After 2 Dec the role is closed.** The README, the role page, the roles page and the Google
   Doc still say "open now"; on 3 Dec they change to "applications closed" (schedule item).
   **Done 4 Dec:** every copy says the role is filled by a team of two.
3. **Stale copies of changed documents.** The new copy check (section 6) lists every copy whose
   source changed since it was last brought into step. On 29 Nov none of the project docs or
   artifacts had a recorded fingerprint yet; the 30 Nov review brings each into step and records it.
   **Done:** all 11 copies are recorded and in step (checked 8 Dec).
4. **Travel window.** Four author items fell in 7-18 Dec (hand check parts 3-5, the full dry-run
   hand check on 16 Dec). Decided at the 30 Nov review; the full dry-run hand check moved to
   19 Dec, after the trip (author, 6 Dec).
5. **Before the flip.** **Done 24 Dec:** the Publish results workflow (built 2 Dec; rehearsed
   locally 17 Dec and on GitHub 23 Dec) published the flip on 24 Dec after five safe stops, each
   fixed the same morning (a missing privacy marker, a typing slip, a page-staging bug, and the
   main-branch rule twice, now met with the author's publishing token). Every draft section was
   cleared (the last, the feed screen, on 23 Dec), the release checklist approved (19 Dec), and T2
   and T4 show "not available" until Shadowserver data arrives.

[Back to contents](#contents)

## 6. Keeping copies in step

A document can have copies outside its file: a Claude project doc, a Claude artifact (an HTML
page), a Google Doc, the Handshake posting. Until 29 Nov these were kept in step by hand, at the
weekly sync review. From 29 Nov a **copy check** does it by fingerprint:

- The private manifest `exploratory/docs/artifacts/copies.yaml` lists every copy with the
  fingerprint of its source when the copy was last updated.
- `python -m snapshot.copies check` lists every copy that is stale, never recorded, or has lost
  its source. The morning report runs it and names what needs updating; the sync review fixes it.
- After updating a copy, `python -m snapshot.copies mark SOURCE` records the new fingerprint.

The generated documents need no copy check: Checks fails whenever the schedule outputs, the
manual, document dates, written dates, credits, exploratory measures, the website home page,
cross-references or diagrams are out of date, so they cannot drift silently.

[Back to contents](#contents)

## 7. How every document stays current with the data

Every pull runs the same chain, so nothing that shows data is updated by hand:

1. **Collect** (the quarterly pull, 06:00 UTC on 1 Jan, 1 Apr, 1 Jul, 1 Oct, and the final run a
   month later): every core source into a frozen bundle with checksums; the quality report; a
   release hold if anything fails.
2. **Evaluate**: the registered measures, T1-T7, from the frozen bundle only.
3. **Hand check** (the author, in the Hand Check app): fix dates and AI credits.
4. **Publish results** (after the author's approval): the report page and its PDF, the website,
   run health, the landing snapshot, the credits block.
5. **Copies**: the copy check names any project doc or artifact to update; the next sync review
   updates it.
6. **Quarterly document refresh** (new, 29 Nov): the day after each final run, Claude reads the
   documents that quote dates or results (the README, How It Works, the role pages, this page)
   and updates them, so no document describes a quarter that has passed.

[Back to contents](#contents)

## 8. The first report: Q4 2026, the pilot

Built by `python -m snapshot.reportpage build`; provisional on 1-2 Jan 2027, final after
1 Feb 2027. It is labeled **pilot**: no Improving, Worsening, Rising or Falling labels, which
start with Q1 2027. Its sections:

1. **Title and status**: "Q4 2026 report (provisional)" or "(final)"; a provisional report says it
   came before the hand check and links to the final one when it exists. A PDF archive copy.
2. **How the three parts fit together**: a diagram of the three separate streams. Part 1 is
   scored; Parts 2 and 3 are exploratory and never feed a label.
3. **Part 1. Core data: the seven scored questions.**
   - At a glance, in four themes: the race and the speed of attack (T1, T3); how long flaws stay
     exposed (T2, T4); how many flaws and breaches (T5, T6); AI's role (T7). Every figure with
     its 90% interval, and one table of them all (the scorecard: each question in plain words, what its number measures and which way is good news, 24 Dec).
   - One section per question, each with its chart: T1 the race (flaws counted, the zero-day
     share, fix dates known only as a range); T2 exposure half-life and T4 old flaws (both need
     Shadowserver; "not measured" in a quarter without its data); T3 speed of attack; T5 discovery
     pressure (with the count check against NVD); T6 breaches (ransomware postings, totals only;
     SEC cyber-incident filings); T7 AI's share (floor and headline).
   - Data and checks: flaws added to CISA's list in the quarter, where fix dates came from, how
     many fix dates are still assumed.
   - Not available yet: each measure that could not be computed, and why.
4. **Part 2. News feeds: attacks that used AI** (exploratory): the AI attack log, entered from
   primary reports only; the monthly feed screens; trends noticed in the quarter.
5. **Part 3. Tool and model sweeps** (exploratory): AI security tools on GitHub and AI models on
   Hugging Face, by how they use AI and what they do. Counts of advertised projects only; no
   usernames.
6. **AI and cryptocurrency** (exploratory, tagged).
7. **Credits**: every source, with its required notice.
8. **About this report**: the run, the source bundle, the method (the registration and
   `docs/EVALUATION_FLOW.md`), and that the page is frozen once published; corrections are dated
   notes.

Published beside it, as separate pages: the pilot witnesses' notes (5 Feb, each under its writer's name or as "a pilot witness"),
and later the comparison with the pilot expectations and the plan evaluation.

The first **scored** report (Q1 2027, 1 April) has the same sections, with the labels and the
companion check beside each.

[Back to contents](#contents)

## 9. The data flow with dates

![Dated data flow: collect, hand check, publish and the two locks, December 2026 to May 2027](diagrams/dated_flow.svg)

Four lanes run across the months: collect, hand check, publish and the two locks. Solid marks are
done, read from the schedule's done field (24 Dec 2026); the author's travel band (7-18 Dec) is
shaded only while it is still ahead. Approved by the author on 29 Nov 2026. Every mark is read from
`docs/schedule/schedule.yaml` (`src/snapshot/datedflow.py`), and `python -m snapshot.schedule
build` redraws it with the annual plan and the calendar feed, so when a date moves the drawing
moves with it; Checks fails if the drawing is out of date.

[Back to contents](#contents)
