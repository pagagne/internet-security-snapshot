# Build-out record (updated 23 Dec 2026)

The author's request of 19 Nov 2026: a record, in the manual, of every question or prompt put to
the author while the study is being built, with Claude's answer or recommendation and the
solution agreed. Only the chosen option is kept; options that were not chosen are left out.
Exploratory figures, contact details, people's names (beyond organisations) and private data are
left out, because this document is public. The full working notes stay in the private session
logs; how each decision was carried out is in the schedule (`docs/schedule/schedule.yaml`) and
the inquiry log (`docs/INQUIRIES.md`).

## 19 November 2026

### Morning: decisions moved up from the 23 November review

1. **Tool-sweep labels and search rules, and the AI-attack log's outside leads.**
   Claude's recommendation: purpose-first labels; a second security term required for SOC 2
   matches; new search terms with copies of known tools counted once; new searches plus an
   outside index as a quarterly coverage check; count attack-log cases per named group when a
   report describes that group's own activity; work the October-November leads before the pilot.
   Agreed: all of the above, except that every outside lead (not only October-November) is worked
   before the pilot. The sweep rules are applied on 21 Nov; the leads are worked by 18 Dec.

2. **Ray / ShadowRay (CVE-2023-48022).** The author asked what it is. Claude explained it.
   Agreed: added as a reference case (`docs/cases/ray-shadowray.md`) for the 8 Feb 2027 review,
   outside the watch-case rule because it was published in 2023.

3. **The cutover.** The author asked what it involves. Claude explained the steps, purpose and
   signs of success. Agreed: the cutover check stays on 23 Nov.

4. **AI infrastructure as a target (proposed X29).** Claude proposed a measure of attacks on AI
   servers and the shared systems AI stacks run on, after checking it could be measured.
   Agreed at first: adopt it, add AI products to the Censys request, and write a note to
   GreyNoise asking to read its AI-product tags. Later the same morning Claude pointed out that
   it overlapped X5 and X11. Agreed: fold it into X5, X11 and the AI-attack log; X29 retired
   as merged.

5. **Internet-facing AI areas not yet covered.** The author asked what else was missing.
   Claude found five areas. Agreed: AI software supply chain becomes X30; floods of
   AI-generated vulnerability reports become X31; AI-written security fixes are probed first;
   indirect prompt injection is context only; leaked AI-provider keys become a new entry route
   in the AI-attack log.

### GreyNoise

6. **The note to GreyNoise about AI-product tags.** Claude drafted it (mail drafting was not
   available, so the text was given in the chat). Agreed: the author sent it.

7. **When to test the AI-tag reading.** Claude proposed waiting for GreyNoise's reply.
   Agreed: a test the next day, giving GreyNoise a day to answer.

8. **GreyNoise replied positively.** Agreed: proceed; the scheduled test was replaced by a test
   run that day. The test showed the 90-day view lists every day for every tag, so the earlier
   reading of "active days" was wrong; Claude corrected the collector to read GreyNoise's
   90-day totals.

9. **Confirmation run of the corrected collector.** Agreed ("let's run it now"): run at once.
   It worked as expected, with no IP addresses collected.

### Other morning items

10. **X26, how much people hand over to AI.** Claude ran a probe and asked which signals to
    keep. Agreed: keep the four signals (GitHub agent pull requests, Cloudflare Radar's
    user-action share, OpenRouter's agent share, and the news log); an outside economic index
    as dated context only; no separate AI-browser signal; a human-approval column in the
    AI-attack log and the news log.

11. **The baseline-year review list.** The full list was larger than two sessions could hold.
    Claude asked how to handle it. Agreed: keep every flagged race date and finish in December,
    in five sessions (23 and 24 Nov; 9, 14 and 18 Dec), with calendar reminders 30 minutes
    before each.

12. **AI-written security fixes.** After the probe, Claude asked how to use it. Agreed: context
    only, beside X26, repeated once a year.

13. **A public commit that briefly carried an exploratory count.** It was removed within minutes;
    Claude asked whether to rewrite the public history. Agreed: leave the history as it is; the
    privacy scan now blocks a push instead of only reporting.

14. **Open questions for the author.** The author asked whether any were left. Claude listed
    them; all were answered above.

### Afternoon: mail and outside advisories

15. **Three emails in the project inbox.** Claude reviewed them: a news-site account welcome, a
    newsletter already handled the day before, and a vendor marketing email. Agreed: nothing to
    apply. A GitHub app permission request was left to the author as an account setting.

16. **The joint advisory on SafePay ransomware (AA26-293A).** The author asked whether the
    study had it. Claude: not before; its flaws are old ones already on CISA's list, and it does
    not mention AI. Agreed: recorded in the news log as context only.

17. **The FBI flash on North Korea's "FaceStealer" scheme.** The author asked whether the study
    had it. Claude: already among the outside leads, not yet in the AI-attack log; recommended
    entering it now. Agreed: leave it for the 18 Dec lead review; a news-log entry records the
    decision.

18. **The FBI's 2024 public notice on generative-AI fraud.** Claude: not held, by design (a
    trend warning, not a campaign, and before the log's period); offered a background entry.
    Agreed: leave it out.

### Afternoon: building ahead of schedule

19. **What to work on next.** Claude recommended the APNIC Labs collector (X20). The author
    asked why APNIC might limit automated reading and what its terms require. Claude: no
    evidence of a limit; the site had not been tested; APNIC publishes no terms for this data,
    and its written permission asks for credit and figures shown as published. Agreed: test the
    site first, then build the collector. The site allowed automated reading, and the collector
    was built.

20. **The row-count check (risk R9).** Agreed ("proceed"): built, comparing each source with
    its last four quarters.

21. **The credits block.** Agreed ("proceed"): one list of every source's credit, printed on
    every report, its PDF, the README and `docs/CREDITS.md`.

### Afternoon: checking the work before the website

22. **Evaluate the day's work and its logic before the website.** Claude found one design flaw
    (the APNIC figures did not match the quarter), two gaps (credits incomplete; the row-count
    check not wired to anything and its threshold never confirmed) and a process slip (an
    unapproved edit to the public README). Agreed: hold the website; make all four fixes.

23. **Which period the APNIC figures cover.** Agreed: the whole quarter, the 90 days ending on
    its last day (for RPKI, APNIC's nearest published window, 112 days, noted with each figure).

24. **What holds a release.** Agreed: zero rows, or fewer than half the average of the last
    four quarters.

25. **What a hold does.** Agreed: it opens a GitHub issue for the author, and publishing waits
    until the issue is closed.

26. **The README edit and the out-of-date sources table.** Agreed: keep the correction, refresh
    the table, and show the changes to the author first. The author approved them, and they
    were published.

27. **The website plan.** The author asked for a list of what the website build includes.
    Claude listed it. Agreed: as listed.

28. **The diagrams.** The author asked for every diagram to be checked before the website.
    Agreed: all fourteen checked; four updated, the rest confirmed current.

29. **The website, the cutover and going live.** The author asked how they connect. Claude:
    the website does not change the cutover, but after the cutover the daily work queue could
    start the website build on its own, and the planned Publish results workflow would not
    refresh the website. Agreed: both items are done only by the primary chat, and Publish
    results also refreshes the website. The website build waits until 17:00, when the author's
    usage renews.

30. **A build-out section in the manual.** Agreed: this document, in the manual's records part,
    not in the operating procedures.

31. **Changing the model or starting a new chat.** The author asked whether a new chat could use
    a newer model. Claude: yes, and the model can also be changed within a chat; a new chat
    becomes primary only when the author says so. Agreed: keep this chat as the primary on an
    upgraded model; schedule the new-chat test for after the pilot.

32. **An independent, adversarial review of the study.** Agreed: around 3 Feb 2027, after the
    pilot's final report, Claude Opus 5.5 (Claude Fable 5.1 until 4 Dec 2026, when the author switched
    it: Fable needs paid usage credits on his plan) reviews the whole study in a new chat outside the
    project, given only the public repository, with past-chat search and memory switched off.
    It covers the method, the race measure, hand-check reliability, dependence on sources,
    statistics, and a privacy reading of every public document for anything from private
    conversations or correspondence. The author decides what to act on; changes to the
    registered core wait for the 15 Mar 2027 review.

### Evening

33. **The README's Mission section, shown word for word on the website, was out of date.**
    Claude drafted an update. Agreed: as drafted. VulnCheck is listed with the collected data
    (from the 1 December test run), two sources are still pending (Shadowserver), the
    international views are marked exploratory with every agency the study uses, and GreyNoise
    and the SANS Internet Storm Center are named as context.

34. **An old open task, "Continue the research window".** The window ended on 15 Nov.
    Agreed: closed as done.

35. **When to approve the pilot-timeline layout on the run-health page.** Agreed: on 23 Nov,
    as planned; the draft label stays until then.

36. **A step-by-step guide for the website.** Agreed: `docs/WEBSITE.md` covers switching the site
    on (4 Dec), approving the draft sections, and how a results publish flows from January.

37. **May a successor approve reports if the author cannot?** Claude recommended a limited,
    written delegation. Agreed: no delegation; results wait for the author, while the runs
    and frozen data continue.

38. **When to name the successor and grant access.** Agreed at first: at the 28 Nov account
    check. Changed on 20 Nov (item 51): no successor.

39. **The details written today for each exploratory measure belong in the manual.** Agreed:
    `docs/EXPLORATORY_MEASURES.md`, built from `config/exploratory.yaml` (one section per
    measure: question, status with its dated note, sources and method), kept in Appendix A for
    now, beside this record, and checked so it can never fall behind the file. The manual's main
    parts are then built up from the build-out records.

40. **The privacy scan flagged three lines in the new exploratory measures document.** They were
    method text already public in `config/exploratory.yaml` (source names such as "Unit 42", the
    fixed list of 57 protocols, a 100-star checking threshold, a sample of up to 100), not study
    results; the push had gone out because the scan did not yet read files before they were
    added. Agreed: mark those three lines as reviewed, tied to their exact wording, so any change
    is checked again. The scan now also reads new files before they are added.

41. **Where is the step-by-step guide for the independent review?** It existed only in three
    schedule entries. Agreed: a guide, `docs/INDEPENDENT_REVIEW.md`, in Part VI of the manual:
    the choices made, the author's eight steps on 3 Feb 2027, what Claude does after, and what
    the brief asks the critic to do.

42. **The critic should see project documentation, but not the private repository, Drive or
    mail.** Claude pointed out that the study project also holds private records (correspondence,
    session logs) and carries primary-chat rules, and that mail and Drive belong to the account.
    Agreed: a separate, clean review project with copies of the working documents only and
    critic instructions; the brief forbids mail and Drive, and the author disconnects both for
    the review. The guide was updated.

43. **A chat promoted to primary should gain the private side.** Claude confirmed that this is
    how promotion already works: only a chat in the study's own project can be promoted, and on
    "you are now primary" it takes over the private repository, the Drive backup and
    correspondence, the study mail, the calendar and the scheduled tasks. The critic's clean
    project never gets them and is never promoted. Added to the review guide.

44. **What to do next tonight.** Claude recommended applying the morning's tool-sweep rules.
    Agreed: applied with tests, the sweep re-run once, every change listed privately, and 50
    changes hand-checked (two rule errors found on the way were fixed before the re-run).

45. **Red-teaming of AI agents found by the new "red team agent" search.** Agreed: counted as AI
    model testing (dual-use); the search stays.

46. **Defensive words in tool names (shield, armour, immune).** Agreed: they count as a
    defensive purpose.

47. **Projects missing only because GitHub's search did not return them.** Agreed: re-checked by
    their address and kept if still public, marked "not found by search this time".

48. **Skills searches picking up unrelated projects.** Agreed: projects found only by those
    searches need a security word in the name or description.

49. **When to build up the manual's main parts from the build-out records.** Agreed: after the
    pilot, on 9 Feb 2027, before the 10 Feb document clean-up and the 17 Feb lock.

50. **Focus for the rest of the evening.** Agreed: the cutover. Claude pre-checked it: the
    Schedule workflow green on every run since 13 Nov, the work queue live and leaving
    primary-chat tasks alone, the finished race-list check retired and two task messages brought
    up to date.

## 20 November 2026

51. **A successor.** The author decided not to name a successor or grant anyone access: the
    study ends in 2028, and if he cannot continue it stops. Nothing is published without him; the
    automatic runs and the frozen data carry on until their keys expire. Zenodo is left out of
    the account check until it is created on 4 Dec (it signs in with GitHub).


52. **Google Project Zero's shorter disclosure deadlines** (90 days to 60 by February 2027, then
    30). Agreed: a note on decision item 28 (where the race clock starts) for the 21 Dec session;
    nothing changes before then.

53. **Cairn, a fifth AI attack framework.** Agreed: added to the tool searches as a dated
    addition, in time for the 25 Nov test run.

54. **Two outside tracking sites built by one researcher.** Agreed: a private coverage check
    only, as set on 19 Nov; nothing from them is published or entered as a case.

55. **Keeping Claude usage low until Thursday 26 Nov.** Agreed: the cutover check, the hand
    checks, the handover test and the 25 Nov tool-sweep test run go ahead; morning reports are
    short (due items, replies, failures) and Sunday's is skipped; Saturday's newsletter review
    covers only new mail; the 23 Nov sync review is one pass over what changed that week (three
    passes again on 30 Nov); the pilot-timeline mock-up moves to 30 Nov.

56. **Guides for the pilot witness.** Agreed (author, 28 Nov 2026): "any way we can create
    guides that would help the pilot witness would be useful." Claude builds a witness guide
    page: for each run, what the registered plan says should happen (in the plan's own words),
    with links to the public evidence (run log, run report, frozen data, checksums); a
    checksum check that runs in the witness's browser; notes kept in the witness's own browser
    and exported as a file for the 5 Feb note, with nothing stored on the study's side; an
    "anything else" box on every step. The guide is optional and never limits what the witness
    looks at or reports (said again in the onboarding call). Draft by 3 Dec for the 5-6 Dec
    getting-started call (moved 28 Nov with the witness choice, item 57); first real use at the
    15 Dec test run.

57. **Pilot witness chosen before the author's travel.** Agreed (author, 28 Nov 2026, card):
    the author has intermittent connectivity from 7 to 18 Dec, so applications close Wed 2 Dec
    (end of day ET) instead of 7 Dec, the choice is made Thu 3 Dec and confirmed by Fri 4 Dec, and
    the getting-started call is held Sat 5 or Sun 6 Dec. Announced the same day on the role page
    and the README; the author changes the Handshake close date; the three applicants so far are
    told by email. Other items in the 7-18 Dec window (hand check part 3 on 9 Dec, the 15-16 Dec
    test run) are reviewed at the 30 Nov sync review. The late window (about 20 Dec) stays as the
    fallback if nobody suitable applied.

58. **Getting ready to lock.** Asked (author, 29 Nov 2026): list what to finish before the locks,
    what keeps changing, what to fix before go-live, how documents and copies stay current, and the
    first report section by section; show it on the calendar; a new dated view of the data flow.
    Done the same day: `docs/LOCK_READINESS.md`; the copy check `python -m snapshot.copies`
    (private manifest of every copy outside its file, with fingerprints; run by the morning
    report); five schedule items (copies-baseline 30 Nov, roles-closed 3 Dec, dated-flow-diagram
    6 Dec, lock-readiness-after-freeze 22 Dec, quarterly-doc-refresh after each final run). The
    dated timeline view was shown in chat; it joins the diagrams once the author approves it.

59. **Sync review questions, 30 Nov 2026** (author, cards after a plain message with each
    option's consequences). (a) **"Way in" coding for AI-attack cases: yes, exploratory only, from
    the January pilot.** Each case in the X3 log gets how the attacker got in (known flaw,
    misconfiguration, credentials, new flaw), linked to the core where a CVE is named; never
    scored; a dated note goes in the 29 Dec OSF update (schedule item x3-way-in, 12 Dec). (b) **A
    flaw that will never get a fix keeps the current rule:** the hand check marks it "no fix yet"
    (one line added to docs/HAND_CHECK.md), so the race measure counts it in the zero-day share;
    no code change. (c) **Hand-check dates kept** during the author's 7-18 Dec travel (9, 14 and
    18 Dec, best effort while travelling). (d) **Agent-skill registries: the official MCP Registry only**
    (option A, after the options were explained in detail; ClawHub not added): a quarterly count with
    each X25 sweep (new servers, share deprecated, organisation versus individual publishers, never
    named), credited, with the Anthropic origin of the MCP standard labelled as a conflict of
    interest (schedule item mcp-registry-sweep, 13 Dec).
60. **Simplifying the working process, 30 Nov 2026** (author, all five items of
    `docs/decisions/2026-11-30-simplify-process.md`, after a plain message with each item's
    effects and risks). (1) Tracked copies cut from 19 to the ones that are read; the project
    copies of OPERATIONS, ANNUAL_PLAN, WORKFLOWS, SOP_MANUAL_RUNS, PILOT_EXPECTATIONS and HANDOVER
    became pointers to GitHub; the How It Works artifact is kept until the witness is chosen,
    then pointed to GitHub (schedule item howitworks-retire, 5 Dec); the Invitation document is
    kept because the author edits it for the 12 Jan reviewer invitation. (2) December's review is
    the three deep-dive passes; Mondays 7 and 14 Dec are automated checks; the full weekly
    review resumes 4 Jan 2027. (3) The morning report messages the author only when something
    needs him. (4) The daily work queue was retired (disabled, not deleted); its Schedule restart
    check moved into the morning report, and every Claude item belongs to the primary chat.
    (5) Dated decision notes move out of the working documents into this log, page by page, as
    the author proofreads; each move is checked in the deep-dive passes.
61. **Email addresses from public sources, 1 Dec 2026** (author, cards after a plain message
    with each option's effects). The watchdog flagged reporters' addresses copied from CVE credit
    lines into the dry run's public review list (issue #109). Decided: the privacy rules protect
    the people the study deals with; data copied unchanged from a public source is not a privacy
    finding (sentence added to `docs/OPERATIONS.md`, "Private by design"). Review lists and run
    reports hide the name part of an email address and keep the domain, which can show where a
    finder works. The older copies (run-reports history, the 1 Dec data download) are left as they
    are (author, 11:12 ET: published data, not sensitive).

62. **What the AI-attack log will answer, 20 Dec 2026** (author, cards after a plain message
    with each option's effects and risks). The X3 log stays exploratory and never feeds a label
    (freeze item 8), but its quarterly questions are written down and locked with the core on
    29 Dec. The author's principle (20 Dec): "Data needs analysis to see trends, then locked in
    for future focus": the cases so far are explored first, and the locked questions are then
    tested on each new quarter. Adopted: (1) the race case by case: for
    each case naming a CVE, days from the flaw going public and from its fix to the first reported
    AI use, and the age of the flaws used (old versus new, beside the I4 age mix); (2) the share of
    cases that got in through a known flaw, each quarter (how much of AI attacking the race
    measures can see); (3) AI-found versus AI-used: whether CVEs counted in the AI-credit measure
    (T7) later appear in AI-run attacks; (4) autonomy and model type: the agent-run share, the
    human-approval step and open versus closed models; (5) an estimate of unreported cases from
    the overlap of the finding routes (new column recording every route that found a case; the
    routes are not fully independent, so the estimate is rough); (6) the reporting lag (new
    column for the date the attack happened, beside the date reported). Columns back-filled for
    all cases from their reports; the analyses built and tested on 23 Dec (author: "Build
    Wednesday"), shown in Part 2 of each report and locked in the freeze prep.

63. **Three exploratory measures added after the lock, 22 Dec 2026** (author, cards after a plain
    message with each option's effects, at the core-freeze session; Claude's recommendations).
    Built after the 29 Dec lock; none decides a label.
    (a) Does frontier AI development move to countries without binding rules? A dated list of
    binding restrictions in force (from the rule text; chip export controls listed apart) and five
    quarterly measures: origin of capable open-weight releases (X12 bar), the capability gap of
    the best unrestricted-country model, largest training runs by country (Epoch AI, terms to be
    checked), lab moves citing regulation, and open-weight use by developer country (OpenRouter).
    The restriction list and the "shifted" rule (two quarters above baseline, check agrees, at
    least 10 releases) are fixed before the first binding restriction takes effect.
    (b) Post-quantum encryption on the defenders' side: Cloudflare Radar (CC BY-NC 4.0, credited;
    API token stored by the author as a GitHub secret): share of human traffic using post-quantum
    key agreement and share of origin servers ready; Censys's count cited as a cross-check only.
    (c) AI attack tooling deployed: four figures read by hand each quarter from Censys's public
    dashboard of agentic offensive frameworks (consoles, hosts, frameworks seen, largest
    framework's share), cited, never collected; dual-use and relabelling caveats printed; nothing
    enters the attack log on a console alone. The author's Censys request may ask for history.

64. **A wider net for T1(a), exploratory, 22 Dec 2026** (author, cards after a plain message;
    Claude's recommendations; proposal in the drafts doc, section 11). From the Q4 2026 pilot an
    exploratory line beside the registered T1(a): the earliest attack signal from every source and
    the best-sourced fix date, each date keeping its source; reported with how many flaws it adds,
    how many days earlier its dates come and the share of fix dates still assumed. Never decides a
    label; proposed for promotion at the 15 March 2027 review if steady and confirmed by the hand
    check. First wave (no new permission): GreyNoise (if its test passes), Microsoft's Security
    Update Guide (exploited flag and release dates), inthewild.io (Apache 2.0) and vendors' CSAF
    advisories; second wave after the lock: national agencies and Linux distribution trackers;
    CrowdSec and Shadowserver when ready. Sensor dates are labelled attempts, not attacks. Each
    source is listed in docs/PERMISSIONS.md before use.
    **First test, 22 Dec (research run 51207847117, 133 KEV flaws from 1 Oct):** inthewild.io had no
    dated reports (dropped again, as on 25 Oct); Microsoft gave 12 fix dates and 3 attack dates, each
    one day earlier than CISA's listing; the gain must come from sensor data and CSAF fix dates.
    **GreyNoise's date field defined, 23 Dec (GreyNoise's answer to the author):** its CVE timeline
    date first_known_published_date is when public evidence of exploitation became available, as
    recorded by third-party sources, not a GreyNoise sighting, an exploit publication date or
    necessarily the start of attacks; GreyNoise has no per-CVE first-observed date. So the field is
    at most a corroborating first-report date, labelled as such, never a first-attack date; GreyNoise
    stays a partial sensor signal (tags, 90-day activity, the study's own weekly first-seen history).
