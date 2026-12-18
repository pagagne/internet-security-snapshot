# Core freeze: decisions before scoring starts (updated 18 Dec 2026)

The core (rules that decide the Improving/Worsening labels) must be final before the
Q4 2026 pilot is scored on 1-2 January 2027. After the freeze it changes only at a March
review (docs/CHANGE_POLICY.md). The exploratory layer stays open at all times.

- **Decision session:** 22 December 2026 (moved from 21 Dec; author, 18 Dec)
- **Freeze:** 29 December 2026 — tag `core-v1.2`, update `prereg/LOCKED.yaml`,
  log in `prereg/DEVIATIONS.md`, file an update on OSF.

## How to read this page

The study has a **core**: the scored rules that decide its headline labels (Improving,
Worsening, Rising, Falling). It also has an **exploratory layer**: extra measures that are
reported but never decide a label. Before the core is locked for 2027, the author goes through
the 30 questions below in one sitting, on 22 December 2026. For each one he chooses:

- **Promote to core**: the measure or rule becomes part of the scored rules.
- **Keep exploratory**: it is still reported, but never decides a label.
- **Drop**: it is no longer measured.
- **Confirm**: an earlier decision stands as written.
- **Change**: a rule is adjusted (the new wording is recorded).

### What happens on 22 December, step by step

1. Before the session, Claude adds the findings of the 15 December test run and a
   recommendation for each item.
2. In the session, the author takes the items one at a time and chooses an answer.
3. The same day, the answer and the reason go into the **Decision** column of the table just
   below, with the date. An item left open says so, with the date it will be settled.
4. Any answer that changes the registered plan also gets a dated row in
   [prereg/DEVIATIONS.md](../prereg/DEVIATIONS.md), so the change is public and explained.
5. On 29 December the locked rules are published as release `core-v1.2`, and the OSF
   registration gets one update listing every change.

### The decisions at a glance

The first table is the short version. The detailed table further down holds the background
and evidence for each item, under the same number.

| # | The question, in plain words | Where it stands now (30 Nov 2026) | Decision (22 Dec 2026) and reason |
|---|---|---|---|
| 0 | How to measure the days from a fix to the first attack, when the sampled flaws are almost never attacked | Decided 23 Oct: measure it on every flaw first attacked in the quarter. To confirm | To be decided |
| 1 | Adopt an improved map that sorts more flaws by their cause, leaving fewer as "other" | Open. New evidence 2 Dec: "other" is 28.5% of eligible flaws today, 13.7% with map v1.1, about 10% with a v1.2 proposal (`proposals/CORE_REFINE_2026-12.md`) | To be decided |
| 2 | Count only companies' required cyber-incident filings with the SEC, or voluntary ones too | Open; the author's preference 15 Dec: count all three kinds (Items 1.05, 8.01, 7.01); hand check of 20 filings 19 Dec | To be decided 22 Dec |
| 3 | Make "speed in the tail" (the fastest attacks) a scored measure | Exploratory; open | To be decided |
| 4 | Keep "time from fix to public attack code" exploratory for a year | Exploratory; open | To be decided |
| 5 | Make "breadth of exploitation" a scored measure | Exploratory; open | To be decided |
| 6 | Bug types exploited | Follows item 1 | To be decided |
| 7 | Share of flaws attacked before any fix (zero-days) | Decided 23 Oct: stays exploratory until March 2027. To confirm | To be decided |
| 8 | The AI-attack log and the other context measures | Stay exploratory; their search lists are fixed before the lock | **Confirmed 6 Dec 2026 (author, decided early):** stay exploratory; the sweep's search terms, languages and pages are frozen before 29 Dec. Reason: making them scored would put hand-picked cases into a label |
| 9 | Add new AI tool names, seen in credits, to the word list | Open. New evidence 2 Dec: the list misses about a third of disclosed AI credits, mostly tools already on the watchlist; proposal: term list v1.3 | To be decided |
| 10 | Narrow the word "gateway", which wrongly picked a data-science server as an edge device | Open | To be decided |
| 11 | Must the AI-credited pick also be reachable from the internet | Open | To be decided |
| 12 | Automatic "yes" when a credit mentions an AI tool or AI lab | Adopted 22-23 Oct. To confirm or adjust | To be decided |
| 13 | Count "Anthropic OSS program" credits as an AI tool (conflict of interest: Anthropic) | Open. New evidence 2 Dec: 120 of 370 candidates match only a lab name; proposal: count them as their own band between the floor and the ceiling | **Decided 15 Dec 2026 (author):** any credit naming an AI company counts in the headline (also a person by affiliation, and a company named with no role); T7 reported as floor and headline, no ceiling (`prereg/DEVIATIONS.md`) |
| 14 | Name a direction for the AI-credit share only when its low and high estimates agree (since 15 Dec: the floor and the headline) | Proposed | To be decided |
| 15 | Report one more AI-credit estimate, from organizations with an AI bug-finding programme | Proposed | To be decided |
| 16 | Data sources waiting for permission | None left. Shadowserver's way of supplying the data is still being arranged; if not by 22 Dec, read by hand for the pilot | To be decided |
| 17 | Who the outside reviewer is | Being recruited; confirm by 1 Mar 2027 | To be decided |
| 18 | Anything else worth measuring by 2028 | Open discussion | To be decided |
| 19 | Show beside each label whether a simple statistical test agrees, and how many flaws it rests on | Proposed | **Adopted 6 Dec 2026 (author, decided early), stronger form:** each label is printed as registered, followed by "supported" or "not supported by the check" and the number of flaws; below 10 flaws the label reads "too few cases". Reason: the registered rule labels noise in about half of quarters; decided before any results |
| 20 | Store dates as ranges, and check the hand checks with a second coder and a pass mark | Proposed | **Adopted 6 Dec 2026 (author, decided early):** dates as ranges; 20 earlier answers re-shown each quarter; a blind second coder on 20 items; pass mark 80% raw agreement and AC1 at least 0.7, below which the quarter is recoded with tightened notes and the release says so; blind cards (no attack date); a Claude fallback is labelled "AI backup check". Reason: set before any hand-check data, so it cannot be tuned |
| 21 | Re-run all of 2027 once more on 1 April 2028, when every flaw has had its full follow-up | Proposed | **Adopted 6 Dec 2026 (author, decided early):** re-run all four 2027 quarters on 1 Apr 2028 as a completeness addendum to the March 2028 annual check; published labels never change. Reason: shows how much late information changed the figures |
| 22 | Which automatic workflows are locked with the core, and how they may change | Lock agreed 25 Oct; details open | **Adopted in principle 6 Dec 2026 (author, decided early):** lock the data-collection workflows, the container and the scoring code (race, evaluate, events modules) in prereg/LOCKED.yaml; they change only at the March review or to fix a breakage, each with a dated deviation; support workflows change with a change-log entry. Exact file list from the 14 Dec workflow document, reviewed 20 Dec. Reason: the 4 Dec outside review found the scoring code was not locked |
| 23 | Use CISA's "active exploitation" date as an attack date | Reported beside KEV as exploratory from the pilot (12 Nov). To decide for the core | To be decided |
| 24 | A quarterly "AI in attacks" panel, shown but never labeled | Proposed | To be decided |
| 25 | How to treat the sharp 2026 rise in published flaws within the comparison year | Notes ready; evidence by 14 Dec | To be decided |
| 26 | What counts as a big change between the first and final run, and how it is explained | Proposal by 14 Dec | To be decided |
| 27 | Backup plans if a core data source stops or changes | Proposal by 14 Dec | **Adopted 6 Dec 2026 (author, decided early):** substitutes are the CVE record and vendor advisories for NVD fields, and OSV or the EU vulnerability database for a CVE or KEV pause; a measure is a gap for a quarter if its source is missing for more than 30 days of it; every substitution is shown on the release and logged. Reason: decided before any source fails, not under pressure |
| 28 | Where the race clock starts, now that fixes go public weeks before their records | Proposal by 14 Dec | To be decided |
| 29 | Aim the fix-date hand checks at the close calls | Proposal by 14 Dec | **Adopted 6 Dec 2026 (author, decided early), with blinding:** every flaw first attacked before or within 7 days after its fix is checked in full, the rest sampled; the script picks, and the checker sees only the fix evidence, never the attack date or why it was picked. Reason: effort goes where a day's error changes the result, without biasing the date |
| N1 | One lock date (29 Dec) for every scored rule, instead of some procedures locking in February after the pilot (4 Dec outside review) | Proposed 5 Dec | **Not adopted 6 Dec 2026 (author, decided early):** the registered February 2027 lock after the pilot stays. Claude had recommended one 29 Dec lock |
| N2 | Beside each headline figure, a version computed only from CISA's public files that anyone can rerun (4 Dec outside review) | Proposed 5 Dec | **Adopted 6 Dec 2026 (author, decided early):** a reporting addition that never decides a label. Reason: lets outsiders check the method end to end where some inputs stay private |

## Timeline and detailed table

```mermaid
gantt
  title From the core freeze through 2027
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  tickInterval 1month
  section Freeze
    Decision session                    :milestone, 2026-12-21, 0d
    Freeze core-v1.2 and OSF update     :milestone, 2026-12-29, 0d
  section Quarterly reports
    Q4 2026 pilot, provisional and final :2027-01-01, 2027-02-01
    Q1 2027 first scored quarter         :2027-04-01, 2027-05-01
    Q2 2027                              :2027-07-01, 2027-08-01
    Q3 2027                              :2027-10-01, 2027-11-01
  section Changing the core
    Core locked, changes only at March review :2027-01-01, 2027-12-31
    Annual review and change window      :milestone, 2027-03-15, 0d
    Old and new versions side by side, four quarters (changed items) :2027-01-01, 2027-11-01
```

After the freeze the core stays locked all year. The only change window is the annual
review on 15 March; any core item changed there (or on <!-- date:freeze-session -->22 Dec<!-- /date -->) is reported in old and new
form side by side for four quarters. The exploratory layer can change at any time.

Each item: decide **promote to core**, **keep exploratory**, or **drop**. Evidence comes
from the two December dry runs (<!-- date:dry-run -->1 Dec<!-- /date -->, and the full run with all available sources on <!-- date:dry-run-full -->15 Dec<!-- /date -->)
and the test runs.

| # | Item | Now | Question for the session | Evidence to bring |
|---|---|---|---|---|
| 0 | **T1(a) cannot be estimated from the cohort** | Core · **decided 23 Oct 2026 (author):** option (a) for the days-from-fix-to-first-attack figure; zero-day share stays exploratory (item 7); cohort and EPSS rule unchanged; for the session: confirm and freeze | Test on Q3 2026: none of the 11 cohort picks reached CISA KEV within follow-up (fewer than 1% of serious CVEs are ever listed), so the registered T1(a) median (patch to exploit across cohort CVEs) is undefined almost every quarter. Options: (a) compute T1(a) on all CVEs first exploited in the quarter (about 100 KEV additions), with fix dates pre-filled automatically and a hand-checked sample; keep the cohort for exposure (T1b, T2) and description; (b) keep as registered and report it as mostly censored; (c) larger cohort; (d) weighted cohort (EPSS-weighted draw, back-tested 2026-10-22: 2-3 exploited picks per quarter but the race estimate stays far too uncertain; would break the EPSS rule); (a+d) combined. | `proposals/T1_OPTIONS.md` (Q3: 0.42% of eligible CVEs exploited; registered cohort averages 0.3-0.4 exploited picks per quarter; back-test table for Q2 and Q3 2026); diagram: `docs/EVALUATION_FLOW.md` §2 |
| 1 | Root-cause map coverage | Core | Adopt map v1.1 (`proposals/root_cause_map_v1.1.yaml`)? It cuts "other/unknown" from 29% to 14% of eligible CVEs (Q3 2026). NVD fill is already in the registered source order and will be implemented regardless (small effect: 11.6% to 10.7% with no CWE). | `proposals/ROOT_CAUSE_MAP.md` |
| 2 | T6(b) SEC Item 1.05 | Core | Keep as is, or add voluntary Item 8.01 cyber disclosures alongside? (Q3 2026, after the collector was fixed to search each form separately: 11 filings, 7 of them original reports) 15 Dec dry run: Item 1.05 alone stays near the minimum of 10 cases; the author prefers counting Items 1.05, 8.01 and 7.01 cyber-incident filings, read strictly (an incident described, not boilerplate) | 15 Dec dry-run review; 19 Dec hand check of 20 filings |
| 3 | X6 Speed in the tail | Exploratory | Promote? It is tool-agnostic and catches faster attackers, incl. self-hosted models | Q3 2026 and baseline-year values |
| 4 | X7 Patch to public exploit code | Exploratory | Keep exploratory until a year of data shows it is stable? | Coverage of PoC-in-GitHub for cohort CVEs |
| 5 | X8 Breadth of exploitation | Exploratory | Promote or keep? | Quarter-to-quarter noise in baseline year |
| 6 | X9 Bug types exploited | Exploratory | Depends on item 1 | — |
| 7 | X10 Zero-day share | Exploratory · **decided 23 Oct 2026:** stays exploratory | Promotion candidate at the 15 March 2027 review, once a year of data shows it is steady (one quarter moves about 7 points either way) | Share of unknown fix dates |
| 8 | X3 AI-run campaign log (with its quarterly web sweep, 26 Oct), X5 AI software, X11, X12, X14-X22 | Exploratory | Stay exploratory (curated or context). X19-X22, the views beyond the US, were adopted at the 12 Nov review, which also agreed the sweep's changes (`docs/decisions/2026-11-12-research-review.md`); the sweep's queries, languages and pages are fixed before the freeze. **Decided 30 Nov 2026 (author):** X3 entries are coded for their way in (CVE or not) as exploratory from the pilot; X25 counts the MCP Registry only (BUILD_OUT item 59) | — |
| 9 | AI credit term list | Core (v1.2) | Promote any watchlist candidates seen in credits by December? | Watchlist scan from the dry run |
| 10 | Slot (a) keyword "gateway" | Core | Too broad: the Q3 preview put Jupyter Enterprise Gateway (a data-science server) in the edge-device slot. Match "gateway" only with VPN/remote-access/SSL/security words? | Edge-slot picks from the baseline preview |
| 11 | Internet-facing rule for slot (d) | Core | Does the internet-facing requirement apply to AI-credited picks too? The preview offered Firefox and FreeBSD. | Slot d candidates in the baseline |
| 12 | Automatic yes for AI credits | Core (adopted 2026-10-22; v1.3 on 23 Oct, author's decision: any mention of an AI tool or frontier AI lab counts as the headline; the registered tool-named count is kept alongside as the low end; re-evaluated on pilot data 2–12 Feb 2027 for the 15 March review) | Confirm, adjust patterns, or revert, in light of the spot checks so far | Spot-check answers; list of auto-accepted texts |
| 13 | Promote "Anthropic OSS program" to the AI term list (headline already counts it via the Anthropic lab name since 23 Oct; this item now concerns only the narrow count) | Watchlist | Credit names a program, not a tool, so it is a hand-check "no" today, yet the program is an AI scanner (Claude models) and the CVE records type it as finder. Promote as a tool name, or keep the strict wording rule? Also: promote other program/service names on the same basis? Same pattern seen in the practice hand check (22 Oct): "Amy Burnett (OpenAI Codex Security)" and "Zheng Yu (DepthFirst AI)" name an organization whose business is AI vulnerability-finding, as a person's affiliation, without saying the tool was used (answered no). Conflict of interest: Anthropic. | Count of CVEs credited to it by December; the program's public description |
| 14 | T7 direction rule | Proposed | Call T7 Rising/Falling only when floor and ceiling agree (two quarters running), else "unclear"? Since 15 Dec the ceiling is not reported, so this reads floor and headline (as `docs/HAND_CHECK.md` already says). Keep the hand-checked figure as the headline number? | Floor/ceiling for the baseline year; first consistency rate |
| 15 | Programme-evidence T7 estimate | Proposed | Report a fourth T7 figure counting credits from organizations with a documented, dated AI-discovery programme (see `exploratory/credit_groups.md`)? Reported only; never decides direction. Promote any such organizations' names in the term list instead? | Q3 2026: about 133 of 139 unclear CVEs come from such organizations |
| 16 | **Sources still awaiting permission** (none since 29 Nov 2026: ransomware.live granted 27 Oct, VulnCheck 11 Nov and Shadowserver 29 Nov; Shadowserver's way of supplying the data is still being arranged, 30 Nov, and is read by hand for the pilot if not settled by 22 Dec) | Asked 20 Oct; follow-ups 9-10 Nov; VulnCheck on from the <!-- date:dry-run -->1 Dec<!-- /date --> dry run (author, 11 Nov) | Any source without a written yes by <!-- date:freeze-session -->22 Dec<!-- /date --> runs under Plan 2 (without it) for the Q4 2026 pilot, with nothing derived from it published; logged in `prereg/DEVIATIONS.md`. A yes that arrives later is switched on at the next quarter's run. The switches are in `config/sources.yaml` (permission, collect, publish), built 26 Oct | `docs/PERMISSIONS.md`, `docs/RESEARCH_PLAN.md` (Plan 1 / Plan 2) **Decided 29 Oct (author, indicator review):** no substitutes inside the registered indicators; without Shadowserver, I1 is hand-read or "not available", I4 uses its registered KEV version and I6 is "not available"; free sources appear only as exploratory companions (X23 beside I4, X24 beside I6). The registered plan is evaluated for justified changes after the pilot (schedule items `plan-evaluation`, 10 and 17 Feb 2027), for the 15 Mar 2027 review |
| 17 | **External reviewer** for the first scored quarter | Promised in the pre-registration. Since 24 Oct: invitation drafted (`docs/reviewer/INVITATION.md`), university postings planned (UGA first), reviewer tasks scheduled (`owner: reviewer` in `docs/schedule/schedule.yaml`), Reviewer's Desk built (`site/reviewer/`) | Who? Candidates (a security researcher, a statistician, a CVE/KEV practitioner). Scope as in the invitation: the Q1 2027 provisional report against the plan, a spot check of three randomly drawn headline figures from spreadsheet worksheets, a sample of hand decisions, and second coder each quarter; credit as named reviewer and Zenodo contributor. Confirm by 1 Mar 2027; review window 3-28 Apr 2027 | Shortlist of candidates |
| 18 | Anything else | — | Brainstorm: what would we regret not measuring by 2028? | Notes |
| 19 | **Companion check beside every label** | Proposed 24 Oct 2026 (reporting addition; the registered rule is unchanged) | Report beside each Improving/Worsening/Rising/Falling label whether a two-quarters-versus-prior-four test at the 10% level supports it, using each quarter's bootstrap standard error? Log it today so it cannot look chosen after results | Simulation: the registered rule labels pure noise in 48% of quarters (61% with autocorrelation); the check in 10% (14%). Code `src/snapshot/labels.py`; `docs/STATISTICAL_REVIEW_2026-10-24.md` point 5 **Added 12 Nov 2026 (risk review, R3):** also show the number of flaws behind each label, so a label resting on a handful of cases is visible; a minimum count is an option. |
| 20 | **Interval dates, X13 and hand-check reliability** | Proposed 24 Oct 2026 (exploratory and quality; no label effect) | Confirm: race fix dates stored as [fix_lo, fix_hi] and attack dates as exploit_hi, zero-day share reported as a range; X13 (whole-population AI-versus-other comparison, defined in `config/exploratory.yaml`); re-shown items raised from 5 to 20 a quarter and a blinded second coder on 20 items, reported as raw agreement, AC1, kappa and Yes/No agreement | `docs/STATISTICAL_REVIEW_2026-10-24.md` points 6, 7 and 9. **Added 26 Oct (author):** a hand-check note "patched early for selected parties (embargo)" with the private date where known, carried at the early end of the fix-date range; the headline keeps the public release date (`docs/cases/php2shell.md`) **Added 12 Nov 2026 (risk review, R6):** a pass mark for second-coder agreement (for example 80% raw agreement) and what happens below it (recode, tighten the coding notes). **Added 18 Nov 2026 (author): fallback if no human second coder.** If no human second coder has joined by 1 Mar 2027, Claude codes each quarter's saved 20-item sample blind (without seeing the author's answers), reported as an "AI backup check", never as a second person, and with its limits stated (Claude wrote the pre-fill rules and drafts the cards; the study is about AI). Any human who joins later codes every saved sample blind, so the year still gets a human agreement figure at the March review. Until then each release says "no human second coder". Decided with the R6 pass mark on 22 Dec. |
| 21 | **2027 closing re-run, 1 April 2028** | Proposed 24 Oct 2026 | Re-run all four 2027 quarters once every 2027 cohort flaw has its full 90-day follow-up (the final run on the 1st of the following month allows only about a month for each quarter's last month), published as a completeness addendum to the March 2028 annual check. Scored labels are not changed | Calendar event 1 Apr 2028; `docs/STATISTICAL_REVIEW_2026-10-24.md` |
| 22 | **Workflow lock** | Agreed 25 Oct 2026 (author): lock with the core on <!-- date:freeze -->29 Dec<!-- /date --> | Which GitHub workflows are locked and how they may change. Proposed: the data workflows (quarterly pull, rebuild check, the Dockerfile) are fingerprinted in `prereg/LOCKED.yaml` and change only at the March review or to fix a breakage, with a dated deviation row; the support workflows (Checks, Schedule, Diagrams, Research, Pages, Backup) may change with a change-log entry and passing Checks. Every workflow has a successful run since its last change before the lock | `docs/WORKFLOWS.md` (<!-- date:workflows-doc -->17 Dec<!-- /date -->), author review <!-- date:workflows-review -->22 Dec<!-- /date --> |
| 23 | **CISA "active exploitation" date as an attack date** | Proposed 27 Oct 2026 (author, research review #2 decided early) | Make T_exploit the earlier of the KEV date and CISA Vulnrichment's first "active exploitation" date? Reported beside the KEV figures as exploratory from the Q4 2026 pilot meanwhile | `docs/RESEARCH_PLAN.md` item 3; whether the first "active" date can be read from the repository history (research-review-prep, 11 Nov) |
| 24 | **"AI in attacks" context panel** | Proposed 29 Oct 2026 (indicator review, after TrendAI's "Not only ARTEX"); author: decide on <!-- date:freeze-session -->22 Dec<!-- /date --> with the X3 data then available | Report every quarter, beside I8 and never labeled: X3 reports in the quarter (all, and confirmed only), their entry routes (CVE or not), the AI attack-tool supply, and X12's model curve (its sources and bar decided 12 Nov)? The Shadowserver fallback is under item 16 | `docs/INDICATOR_REVIEW_2026-10-29.md` (map of indicators to sources) |
| 25 | **I5 / T5: the 2026 surge inside the baseline year** | Raised 1 Nov 2026 (author), after the practice evaluation of Q3 2026 and the new count check. Notes: `docs/decisions/I5_BASELINE_NOTES.md` | How should the first growth labels treat a baseline year that contains an unusually sharp rise in published CVE records? And which form of the measure is scored: the year-over-year growth rate (Section 6, I5) or the seasonally adjusted level of the monthly series (Section 9, T5)? Options and Claude's recommendation are in the notes | Backfilled quarterly counts 2017 to Q4 2026 with the NVD cross-check (quality report 2b); year-over-year rates for the 2026 quarters; where Q4 2026 sits against the baseline median; PELT changepoints on the monthly series; the companion check (item 19) applied to the pilot. Prepared privately by Claude by 14 Dec |
| 26 | **Big provisional-to-final changes** | Raised 12 Nov 2026 (risk review, R4) | What counts as a big change between the provisional and final run (for example a headline median moving more than 20%, or a label flipping), and how the final release explains it? | The 1 and 15 Dec dry runs; Claude's proposal (schedule item `risk-freeze-proposals`) |
| 27 | **Contingency plans for core sources** | Raised 12 Nov 2026 (risk review, R8) | If CVE records, CISA KEV, NVD fields or SEC Item 1.05 filings stop or change mid-year: which substitute is used (CVE record and vendor advisories for NVD fields; OSV or EUVD for a CVE or KEV pause), and when a quarter is declared a gap for a measure? Plan 2 covers permissions only | NIST's April 2026 enrichment cut; the SEC's Regulation S-K review (comments as late as October 2026); Claude's proposal |
| 28 | **Where the race clock starts** | Raised 14 Nov 2026 (author, from the weekly newsletter review) | Research published in November 2026 ("The Patchless Window") found the gap between a public open-source fix and its CVE record grew several-fold during 2026, while public exploits appeared within hours of the fix. Should the defender and attacker clocks keep starting from the dates now registered, or should the fix-public date be recorded alongside them (as exploratory, or as a sensitivity check) so weeks of hidden exposure are visible? Note added 20 Nov 2026 (author): Google Project Zero is shortening its disclosure deadline from 90 days to 60 by February 2027 and 30 by January 2028, citing AI-speed patch analysis, so the gap between a fix and its public details may shorten during the study. | The research itself; the VulnCheck KEV and XDB dates the study already holds; Claude's proposal (schedule item `risk-freeze-proposals`) |
| 29 | **Aim the fix-date hand check by how close the call is** | Raised 15 Nov 2026 (author, after the private fix-date probe `fixdate_wide`) | Today every assumed, disclosure-only or flagged fix date is checked, while vendor dates are not. Proposed: check in full every flaw whose first attack falls before, or within 7 days after, its candidate fix date, whatever the date's source (these decide the attacked-before-fix share); check a seeded sample of flaws first attacked more than 30 days after the fix; keep checking every flagged revision and every flaw whose sources disagree by more than a day. About the same effort, aimed where a day's error changes the result. New sources added little (commercial vendors rarely publish CSAF); release-calendar hints adopted 15 Nov | The probe's private summary; `docs/HAND_CHECK.md`; Claude's proposal (schedule item `risk-freeze-proposals`) |

Rules of thumb for promotion: computed from free data already collected; defined
before seeing its trend; stable enough that two quarters running in one direction
means something; does not depend on hand judgment beyond the existing checks.
