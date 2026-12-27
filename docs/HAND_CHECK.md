# Hand-check procedure (updated 27 Dec 2026)

Some items are flagged by code but need a person to confirm them before they count.
Nothing unverified is ever estimated or filled in: an item that is not confirmed is left
out and reported as pending.

## What is checked by hand

1. **AI-credit matches** (T7, cohort category d): CVEs whose credits contain a term from
   `config/ai_credit_terms.yaml`.
2. **Internet-facing status** for cohort CVEs in category (c), "any other product". Not asked for
   category (d), the AI-credited pick (author, 22 Dec 2026, freeze item 11): it may be a browser,
   library or desktop product, and reports say it is not comparable with (a)-(c) on exposure.
3. **Patch dates** (T_patch) for cohort CVEs, confirmed against the vendor's advisory.
   Two rules for every fix date (author, 16 Nov 2026, after the validation check):
   - **The fix date is the day the first fixed version was released** (the hotfix, release or
     package the vendor says fixes this flaw), even when the advisory or bulletin came out
     later. A later advisory date is not the fix date.
   - **An upgrade counts as the fix** when the vendor, or its release notes, says the newer
     version fixes, or is not affected by, this flaw; the fix date is that version's release
     date. Advice to upgrade without that statement, or a disputed fix, is "no fix yet" (or
     "unknown"), with a note why. The fix date is when the fix was available from the vendor,
     not how easy it is to apply: note any cost or hardware limit (a paid licence, new hardware)
     on the card without changing the date (reworded 16 Nov 2026, author).
   - **A product that will never be fixed is "no fix yet"** (author, 30 Nov 2026): an abandoned
     or end-of-life product, or a vendor that says no fix is planned, is marked "no fix yet" with a
     note why. That is what lets the race measure count it as attacked before any fix (the zero-day
     share); left blank, it would drop out of both figures. Example: CVE-2026-131914
     (Idunno.AntiCsrf), added to CISA's list on 24 Nov 2026.

   **Where fix dates come from (added 18 Nov 2026, author's request).** Before the hand check,
   the code proposes a date for each flaw, trying these sources in order and stopping at the
   first that answers (`src/snapshot/fixdates.py`):
   1. GitHub links in the CVE record: a release, a GitHub security advisory, or a fixing
      commit.
   2. Microsoft's Security Update Guide (release date).
   3. Cisco's advisory, in its machine-readable (CSAF) form.
   4. Linux kernel fixing commits named in the CVE record.
   5. Siemens's advisory (CSAF).
   6. Red Hat's machine-readable status file (CSAF VEX): its earliest vendor fix.
   7. Palo Alto Networks's advisory.
   8. OSV: a fixing commit named for the flaw.
   9. deps.dev: the release date of the first patched version of an open-source package.
   10. A full date written in the address of an advisory link.
   11. The vendor's disclosure date in the CVE record. This is not a fix date, so it always
       goes to the hand check.
   12. Otherwise none: the date is marked "assumed" (the CVE's publication) and goes to the
       hand check.

   For Microsoft, Adobe, SAP, Oracle and Android, a note says when the date falls on the
   vendor's regular release day (a sign it is right; the date is never changed). Commit dates,
   OSV, advisory-link dates, disclosure dates, assumed dates, and vendor advisories whose history
   says the fixed versions changed later are always flagged. Every flagged date is checked by
   hand against the vendor's own advisory (12 Nov 2026 decision), which is how flaws from
   vendors with no machine-readable advisories (Fortinet, Ivanti, Check Point and others) get
   their fix dates. Decision item 29, adopted 6 Dec 2026 (author): every flaw first attacked
   before, or within 7 days after, its fix is checked in full and the rest are sampled; the
   script picks, and the checker never sees the attack date or why a flaw was picked.

   **Where to look when the links don't settle it (added 18 Nov 2026, author's request).** The
   Hand Check app already gives each item its own links: the CVE record, the NVD page, a
   product search, and the advisory or patch links in the CVE record (see the app's guide).
   When those do not show a dated fix, try these, in order:
   1. The vendor's own advisory list. For the vendors that most often need a hand check
      (addresses checked 18 Nov 2026):
      - Fortinet: https://www.fortiguard.com/psirt (advisories are usually published on the
        second Tuesday of the month)
      - Ivanti: https://www.ivanti.com/blog/topics/security-advisory (monthly posts linking
        each advisory)
      - Check Point: https://support.checkpoint.com/security-advisories
      - Oracle: https://www.oracle.com/security-alerts/ (Critical Patch Updates and Security
        Alerts)
      - JFrog: https://docs.jfrog.com/releases/docs/jfrog-security-advisories
      - SonicWall: https://psirt.global.sonicwall.com/vuln-list
      - Citrix and NetScaler: https://support.citrix.com/securitybulletins/
      - Apple: https://support.apple.com/100100
   2. The product's release notes, or its GitHub releases page: the release date of the first
      version the vendor says is fixed.
   3. The Wayback Machine (https://web.archive.org): the first saved copy of the advisory or
      release page showing the fix. That date is the latest the fix can have appeared, not the
      fix date itself; note it on the card.
   If none settles it, mark the date "unknown" with a note (rule 3 above). Add any vendor that
   keeps coming up to this list.
4. **Ground-truth reference dates** for the validation cases (done once, before the run).
5. **Three quarterly downloads for the exploratory measures** (HHS list since 29 Oct 2026; UK
   list and the AI-server check added 26 Dec 2026). Step by step in "Quarterly hand downloads"
   below. Each is exploratory: never scored, kept private until reported.

## Quarterly hand downloads

Done once a quarter in the hand-check window (the 4th to the 28th), about 20 minutes for all
four. These sites refuse automated readers, so a person opens them in an ordinary browser, as
each site allows; nothing is worked around. Attach each file to the primary chat and say which quarter it is for. Claude keeps only
quarterly counts: no organisation names, no addresses, nothing about a single host.

### A. US health breaches, HHS list (X17), about 5 minutes

1. Open https://ocrportal.hhs.gov/ocr/breach in your browser. The page opens on "What You
   Should Know Before Filing", with two boxes (checked by the author, 26 Dec 2026). In the
   left box, "Breach of Unsecured Protected Health Information", click **View HIPAA Breach
   Reports**. Leave the right box (42 CFR Part 2, substance-use treatment records) alone: X17
   counts HIPAA breaches only. The reports page opens on "Cases Currently Under Investigation"
   (breaches of 500 or more people reported in the last 24 months).
2. The reports page has three tabs at the top left: **Under Investigation** (open), **Archive**
   and Help for Consumers (checked by the author, 26 Dec 2026). On Under Investigation, look at
   the grey bar "Breach Report Results" above the table: at its right end are four tiny icons
   (a green one, a red PDF one and two grey ones). Hover over them to see their names and click
   the CSV one; if there is no CSV, the green spreadsheet (Excel) one is fine. Save the file as
   `hhs-open-YYYY-MM-DD`, using today's date and keeping its extension.
   Leave "Show Advanced Options" alone (no dates, types or states filled in): the whole list
   is wanted, and Claude picks out the quarter and the hacking cases.
3. Click the **Archive** tab, wait for the table to load, and download it the same way from the
   icons on its "Breach Report Results" bar. Save it as `hhs-archive-YYYY-MM-DD`.
4. Attach both files to the primary chat with the words "HHS list for Q_ YYYY".
5. Claude counts, for the quarter, breaches of type "Hacking/IT Incident" and the people
   affected, and deletes the entity names before anything is saved.

If the icons are missing or the download fails, note it in the chat; the report then says the
HHS count was not read that quarter. In a heavy quarter this step may wait until the final run.

### B. UK breach figures, ICO incident trends (X22), about 5 minutes

1. Open https://ico.org.uk/action-weve-taken/complaints-and-concerns-data-sets/data-security-incident-trends/
   in your browser (it may show a short browser check first; that is normal for a person).
2. **Check the licence (a glance each quarter).** The terms were read on 29 Oct 2026 (Open
   Government Licence v3.0, `docs/PERMISSIONS.md`); this check only catches a change. Look on the page, or on its
   linked "copyright" or "reuse" page, for the words "Open Government Licence". If it says so,
   carry on. If it names other terms, stop and tell Claude; nothing is downloaded until the
   terms are clear.
3. Note the quarter the data reaches: the page says "The figures reported here are based on
   the number of reports ... received by the ICO up to Q3 2026" (as seen 26 Dec 2026); the
   "Latest updates" line at the top can be opened for the dates.
4. Scroll past the dashboard (it cannot be printed) to "A downloadable version of the data".
   Click the file link named like **Data Security Incidents Trends Q1 2019 To Q3 2026** (a file
   of about 36 MB) and save it as `ico-trends-YYYY-MM-DD`, keeping its extension. The glossary
   link below it is not needed.
5. Attach it to the primary chat with the words "ICO data for Q_ YYYY", and copy the "Latest
   updates" line into the message.
6. Claude keeps only the quarterly counts of reported incidents (cyber and non-cyber, by
   sector). The ICO warns that one report can appear on several rows when it has several
   characteristics, so Claude counts reports, not rows. The data set has no organisation names; the credit line is "Information
   Commissioner's Office, Data security incident trends, Open Government Licence v3.0".

The ICO's own "Limitations in this release" (read 26 Dec 2026, shared by the author) matter for
how X22 is reported: the data starts in Q1 2019; categories, incident types and sectors are the
ICO's best fit; its cyber or non-cyber split is under review, so that split is reported with
caution; some cases, which may include larger and more serious breaches, sit in a separate
system and are missing; the figures reflect the first report only and count only breaches that
were found and reported. The report repeats these points beside any ICO figure.

The ICO publishes about a month after a quarter ends, so the January window usually reads the
data up to the previous quarter but one; the report says which quarter the data reaches.

### D. Japan breach reports, PPC quarterly report (X22), about 3 minutes

Added 26 Dec 2026 (author: "I want Japan in that slice"). Japan's Personal Information
Protection Commission publishes a short PDF each quarter, about two months after the quarter
ends (for example the July to September 2026 report came out on 25 Nov 2026). Its terms are the
Public Data License 1.0: free use with the source named.

1. Open https://www.ppc.go.jp/ in your browser and search the site for 漏えい等報告の処理状況
   (or open the press-release list, 報道発表). The newest item is titled like
   "令和８年度第２四半期における漏えい等報告の処理状況".
2. Open its PDF (the file name ends in `quarter-report_roueihoukoku.pdf`) and save it.
3. Attach it to the primary chat with the words "Japan PPC report".
4. Claude reads the tables: reports processed each quarter (businesses, national bodies, local
   governments) and, for businesses, reports where a malicious purpose is suspected (不正の目的;
   this covers unauthorized access). Only counts are kept; the report has no organisation names.

If the newest report is the same one as last quarter's, say so; Japan's quarters run April to
June, July to September, October to December and January to March.

### C. Exposed AI servers, Shadowserver dashboard (X11 exposure half), about 5 minutes

Shadowserver allows the study to read its public dashboard by hand and cite it (29 Nov 2026);
its dashboard refuses GitHub's servers. **As of 26 Dec 2026 Shadowserver's list of report types
shows no report for AI services (Ollama, vLLM and the like), so this step may find nothing.**
It is kept so that a new AI category is noticed the quarter it appears.

1. Open https://dashboard.shadowserver.org in your browser, then choose **General statistics**,
   **Time series** (walked through with the author, 26 Dec 2026).
2. Remove the preset sources (click the × on "sinkhole" and "sinkhole6"), click into
   **Sources** and type: ollama, llm, ai, model; then type scan and read the list for anything
   AI-related (Jupyter, Ray, ComfyUI, vLLM, MCP). Also type ai in **Tags**: on 26 Dec 2026 it
   offered only attack tags (ai-attack-framework, ai-pentestcode-attack), which need a
   honeypot source and are not exposure data; note any new AI tag.
   **AI attack tags, one screenshot every quarter (author, 26 Dec 2026).** Click Reset; in
   Sources type honeypot and choose it; in Tags type ai and pick each AI tag from the list (do
   not type the full name); Date range 1 year; Group by Tag; Update. Press "Download as PNG"
   and send the picture. On 26 Dec 2026 the chart showed a single day in mid-September 2026
   (about 22 addresses); the screenshot shows whether these tags start filling up.
3. **If nothing matches:** tell Claude "No AI category on Shadowserver this quarter". Claude
   records it; the slice stays half collected.
4. **If a category matches:** set the date to the last day of the quarter, the region to
   "World", and read the total of unique addresses. Write down the category name exactly, the
   date, and the number, and take a screenshot. Do not open per-country or per-network views
   below that level, and never download host lists.
5. Send the name, date, number and screenshot to the primary chat. Claude records the count
   with the citation "The Shadowserver Foundation, dashboard, read by hand on (date)" and asks
   you before the slice is marked collected (the first reading becomes the baseline).

The other route to this half is Censys (the author's application, not yet granted).

## How a review works each quarter

1. After the pull, the code writes `review/<quarter>.csv`: one row per item, with the
   evidence (exact credit text, product, vendor link) and a suggested decision.
2. Identical credit texts are grouped, so one decision covers every CVE that uses it.
3. Decisions already made in earlier quarters are applied automatically from
   `review/decisions.csv` and listed as "already decided".
4. The author marks each new row **yes** or **no**, with an optional note, in the Hand Check
   app (below).
5. Only rows marked yes are used. Unreviewed rows are excluded and reported as pending.
6. The review file, decisions, reviewer and date are published in the quarter's bundle.
7. If the pull opened a **Release hold** issue (a source with zero or unusually few rows), the
   hand check still goes ahead on the list as delivered; the hold only stops publishing until
   the author closes the issue (docs/WORKFLOWS.md, section 1).

## The minimum in a heavy quarter (R16)

Approved by the author on 23 Dec 2026 (risk review, watch-list W12; drafted by Claude the same day).
It applies only when W12 fires: the hand check is not finished 5 days before the window closes, or
has run past 3 hours. Claude tells the author that day and lists what is left in each group.

**Must be done every quarter (the core), in this order:** (1) approve the provisional draft;
(2) the AI-credit matches with credit texts not decided before (T7), because unreviewed rows are
left out and shown as pending, so a skipped row would lower the headline count; (3) the cohort fix
dates and the slot (c) internet-facing checks, with backups when a pick is a "no"; (4) the race's
close calls (decision item 29): every flagged fix date for a flaw first attacked before its fix or
within 7 days after it. About 45 to 60 minutes in a normal quarter. These are never deferred: if
they are not finished, the report waits.

**May wait in a heavy quarter:** (5) the sample of the other flagged race dates, moved to the
final-run check on the 2nd of the following month (if still not done then, the report says the
sample was not checked); (6) the 20 re-shown items for consistency, which may be skipped (the report
says consistency was not measured that quarter); (7) the three quarterly hand downloads (HHS,
ICO and the Shadowserver AI check, exploratory), moved to the final run; (8) confirming new attack-log candidates (X3, exploratory),
moved to the next quarter's window, with unconfirmed cases left out of the counts.

**How a deferral is recorded:** a dated line in `review/<quarter>-deferrals.yaml` for each deferred
group (what, how many items, why, and when it will be done); one plain sentence in Part 1 of the
report ("Hand check: all core items done; deferred: ..."); and the item is carried to the final run
or the next window. A deferred item is never dropped silently, and never decided by the code in the
author's place.

## The Hand Check app

Hand checks are done in a private web app (source: `apps/hand-check.html`; its user
guide is kept privately), not in a spreadsheet. After each data run, Claude loads that quarter's review list into it. The app
shows one item at a time (AI credits and cohort picks as separate sections), saves every
answer as it is made, tracks time spent, and ends with a report.

How results flow into the study:
1. The author answers items in the app; answers are saved in the app's own database.
2. When the author says the list is done, Claude reads the answers and writes them to
   `review/decisions.csv` in this repository (one row per item: decision, fix date and its
   status, time, note), committed with a dated message. Earlier decisions carry over to
   later quarters automatically.
3. The evaluation uses only `review/decisions.csv`, so every hand decision behind a
   published number is public and reviewable.
4. A CSV copy can also be saved from the app's Report view as a personal backup.

## How the hand check fits the random draw

Each month's pick in every slot comes from a seeded random draw (`config/cohort_rules.yaml`,
`selection`). The review file lists, for slots (c) and (d), the CVE at the top of the
draw order. Mark it yes or no:

- **Yes:** it is the month's pick for that slot.
- **No:** it is recorded as skipped with the reason, and the next CVE in draw order is
  added to the next review file. You never choose which CVE comes next; the draw does.
- A slot stays open until its pick is confirmed, so an unanswered item holds that slot
  (and only that slot) back.

## What counts as AI involvement (author's rule, since 2026-10-23)

**Any mention of an AI tool or a frontier AI lab in the credits counts**, whatever the
wording: "using Codex", "found by Big Sleep", "Claude Opus 5", "in collaboration with Claude
and Anthropic Research", "Trail of Bits in collaboration with OpenAI", "Amy Burnett of
OpenAI", "Alex Matrosov with Claude, Anthropic". The reasoning: people credited from an AI
company can be taken to be using AI, and credits rarely say how a flaw was found, so
judging each wording adds work without adding information. These credits are counted
automatically (`config/ai_credit_auto_accept.yaml`, v1.3).

Still sent to the author:
- Name collisions: a person or handle that happens to match a term ("Claude Bernard",
  "Qwen (VulDB User)").
- Wording that makes the AI the subject of the flaw ("vulnerability in Claude", "prompt
  injection").
- Qihoo 360, a security company rather than an AI lab, whose credits usually name human
  researchers.

A random 10% of automatic yeses (at least three) still comes to the author as spot checks,
mainly to catch name collisions; a "no" on a spot check suspends the rule that accepted it
until it is reviewed.

**The narrower count is kept alongside.** Credits that name an AI *tool* in a clear role
("using", "found by", a model name with its version, "in collaboration with" a tool) are
also counted separately, with lab names ignored. This is the measure as registered, and it
is the low end of the T7 range (below). The gap between the two shows how much of the
headline rests on lab affiliation; for example, if AI labs hire more security researchers,
the headline rises even if AI use does not.

History: automatic yes for clear patterns adopted 22 Oct; "in collaboration with" removed
22 Oct after a practice spot check; restored and extended to labs 23 Oct; any mention of a
tool or lab 23 Oct. All logged in `prereg/DEVIATIONS.md`. The rule is re-evaluated on the
Q4 2026 pilot data in February 2027, before the 15 March review.

## Criteria for the remaining hand decisions

The few credits that still reach the author are name collisions and edge cases. Count a
credit as AI involvement if it names an AI tool, model or agent, or a frontier AI lab, in
any role other than as the thing that had the flaw. Do **not** count:

- A person's name or handle that happens to match a term ("Claude Bernard", "Qwen (VulDB
  User)").
- Credits where the AI product is the subject of the flaw, with no sign an AI tool helped
  find it.
- Security companies that are not AI labs (Qihoo 360, Google Project Zero as a human team;
  its AI tool Big Sleep is matched separately).

When the text is genuinely unclear, the decision is **no**, with a note.

## Two versions reported

T7 is reported each quarter under the registered term list (v1.0) and the current list,
with the current list labeled as a deviation. See `prereg/DEVIATIONS.md`.

## T7 as a range

Credits often do not say how a flaw was found, so T7 is reported as a range each quarter
(`src/snapshot/t7.py`), with one denominator, all CVEs published in the quarter:

- **Low end (AI tool named):** credits naming an AI tool in a clear role, lab names
  ignored; the measure as registered; no judgment involved.
- **Headline (AI tool or lab mentioned):** any mention of an AI tool or frontier AI lab,
  plus any credits the author answered yes to.
- **Ceiling (no longer reported, 15 Dec 2026):** every credit mentioning any listed AI term.
  Under the 23 Oct rules it always equalled the headline, so it was dropped
  (`prereg/DEVIATIONS.md`, row of 15 Dec 2026).

Q3 2026 (test data, rules of 23 Oct): low end 0.43%, headline 0.81% of 36,732 CVEs.
A direction is called only when the low end and the headline move the same way (two quarters
running against the median of the previous four); otherwise T7's direction is "unclear".
Borderline calls can move the hand-checked figure within the range but cannot create a
trend on their own. (Direction rule adopted at the decision session on 22 December 2026.)

## Consistency of hand decisions

Each quarter, 20 earlier author decisions are shown again, unmarked, among the new ones:
AI-credit texts, fix dates and slot (c) internet-facing calls, drawn by a seeded sample
(`snapshot.decisions.retest_items`). Fix-date items show the pre-fill the author saw the first
time, never the earlier answer. A re-shown answer is recorded with `retest=True` and never
replaces the original decision. Consistency is published per kind
(`snapshot.decisions.consistency_by_kind`): the same yes/no answer for credits and slot (c),
and for fix dates the same status with dates within one day. Each rate carries its one-sided
90% lower bound: if all 20 match, consistency is at least 89% (with 5 it was only 63%; five
items were used until 24 Oct 2026). About 8 extra minutes a quarter.

## Second coder

Consistency cannot reveal a bias the author applies the same way every time; a second,
independent coder can. Each quarter, after the author's hand check, `snapshot.agreement`
draws 20 of the author's decisions (up to half from uncertain cases: marked unsure, fix date
corrected, unknown or "no fix yet", pre-fill assumed or flagged), writes them without the
author's answers for the second coder, and keeps the sampling weights in a separate file the
coder does not see. The coder answers in that file, or in the Hand Check app as a batch whose
metadata names them; their answers go to `review/second_coder.csv`, never to
`review/decisions.csv`. Reported: raw agreement, Cohen's kappa, Gwet's AC1 and agreement on
Yes and No for the yes/no checks, and the share of fix dates within one day with the median
difference, weighted back to the whole batch. Pooled over the year for the March review.
Nothing here decides a label. The second coder is lined up with the external reviewer
(decision item 17). Decision item 20 (adopted 6 Dec 2026, author): the pass mark is 80% raw
agreement and an AC1 of at least 0.7; below it the quarter is recoded with tightened notes and
the release says so; cards are blind (no attack date). If no human second coder has joined by
1 Mar 2027, a blind check by Claude stands in, labelled "AI backup check", never as a second
person, with any later human coding every saved sample.

## How to read T7: disclosed, not total

T7 counts flaws whose credits *say* an AI tool took part. It depends on the finder
choosing to disclose it. Discoveries made with hosted AI services are often credited
(the lab may share the credit), while discoveries made with models run privately on a
researcher's own machine, such as open-weight models, usually are not. As local models
improve, T7 can lag real AI use, or even fall while use rises. Every report states this
next to the T7 figures, and a change in T7 is described as a change in *disclosed* AI
involvement.

See `docs/EVALUATION_FLOW.md` for where each hand check feeds into the measures.

## Time per quarter (estimate, 24 Oct 2026)

From the practice round (about 30-60 seconds per item) and the rules as of 24 Oct:

| Part | Items | Time |
|---|---|---|
| Approve the provisional draft (1st-3rd) | 1 | 20-30 min |
| AI credits: spot checks and edge cases | about 10-15 | 5-8 min |
| Cohort: fix dates and slot c checks | about 12 picks + 3-6 candidates | 15-20 min |
| Race: flagged fix dates of newly attacked flaws | about 60 (or a sample of about 15-20) | about 60 min (or 15-20 min) |
| Re-shown items (consistency) | 20 | about 8 min |
| Quarterly hand downloads: HHS, ICO, Shadowserver AI check (X17, X22, X11) | 3 files or notes | about 15 min |
| **Hand-check window total** | | **about 1½ hours** (every flagged race date checked) |
| Final-run check (2nd of the following month) | new rows only | 15-30 min |

Decided 12 Nov 2026 (author): every flagged race fix date is checked, not a sample. How the
checks are aimed at the closest calls is decision item 29 (adopted 6 Dec 2026, with blinding). The same choice applies to the baseline year (four quarters of newly attacked flaws, roughly
200-250 flagged dates if all are checked), which the race labels compare against.

Baseline year, as built on 19 Nov 2026: 230 flagged race dates plus about 50 minutes of cohort
and AI-credit items, about 4½-5 hours in all. Every flagged date is checked (12 Nov decision);
the author's decision of 19 Nov spreads the work over five sessions, two in November and three
in December (9, 14 and 18 Dec), all in the Hand Check app's "Baseline year" list.

