# Latest results

[Back to the landing page](README.md)

## Schedule

<!-- schedule:begin -->
<!-- Generated from docs/schedule/schedule.yaml (milestones); edit there, then run python -m snapshot.schedule build. -->
| Date | Milestone |
|---|---|
| 20 Oct 2026 | Pre-registration registered on OSF (DOI 10.17605/OSF.IO/3XT82) |
| 28 Oct 2026 | Censys research-access application sent (written by the author) |
| 1 Nov 2026 | APNIC Labs permission to publish country figures (X20; docs/PERMISSIONS.md) |
| 10 Nov 2026 | Censys declined research access; exposure figures from other sources (docs/PERMISSIONS.md) |
| 11 Nov 2026 | VulnCheck permission for derived statistics from VulnCheck KEV (attribution only) |
| 17 Nov 2026 | GreyNoise Research Community Access granted (X28; credit "Data provided by GreyNoise") |
| 17 Nov 2026 | Validation passed, 4 of 5 reference cases (review/VALIDATION_RESULT.md) |
| 18 Nov 2026 | GreyNoise agrees to a weekly collection and a private six-month history of daily counts |
| 18 Nov 2026 | Backup sign-in narrowed to its own Drive folder (risk safeguard R27); weekly backup with rebuild test (R26) |
| 19 Nov 2026 | Attacks on AI infrastructure folded into X5, X11 and X3; new exploratory measures X30 (AI software supply chain) and X31 (AI-generated reports) (author's decisions) |
| 23 Nov 2026 | Cutover - the repository's schedule runs the study (docs/OPERATIONS.md) |
| 29 Nov 2026 | Shadowserver permission to download its public dashboard series by script for the study, non-commercial, citing Shadowserver (docs/PERMISSIONS.md) |
| 1 Dec 2026 | Dry run on Oct-Nov 2026 data (unscored; started by the Schedule workflow) |
| 4 Dec 2026 | Public landing page (GitHub Pages) and Discussions opened; project links shared from here on |
| 15 Dec 2026 | Full dry run with all available sources (1 Oct-14 Dec data; unscored) |
| 22 Dec 2026 | Core-freeze decision session (docs/CORE_FREEZE_DECISIONS.md) |
| 29 Dec 2026 | Final core freeze: tag core-v1.2, OSF update |
| 1 Jan / 1 Feb 2027 | Q4 2026 pilot: provisional / final |
| 1 Mar 2027 | External reviewer confirmed (decision item 17) |
| 15 Mar 2027, then yearly | Annual review and change window; annual check of free numbers from March 2028 |
| 1 Apr / 1 May 2027 | Q1 2027, first scored (confirmatory) quarter: provisional / final, with the external review published beside the final |
| 3-28 Apr 2027 | Independent external review of the Q1 2027 provisional report |
| 1 Feb 2028 | Q4 2027 final: last quarter of the first year |
| 1 Apr 2028 | 2027 closing re-run with full follow-up |
<!-- schedule:end -->

> **PRACTICE RUN, not a result.** Built end to end from the study's full practice run of 2026Q4 (2026-12-22T2018Z-practice_eval), a quarter outside the registered study, collected before the quarter ended and with fix dates before the author's hand check. The real results start with the pilot report (Q4 2026, from 1 Jan 2027) and the first scored quarter (Q1 2027, reported 1 Apr 2027).

## How to read this page

Each quarter the study answers seven questions, numbered T1 to T7, that were registered in advance. Each question is measured by one or two numbers; the table has one row per number.

- **T1 The race.** Are defenders closing exposed flaws faster than attackers exploit them? Median days from the fix to the first attack, for every flaw first added to CISA's exploited list in the quarter. Larger is better for defenders.
- **T2 Exposure half-life.** How fast do vulnerable systems disappear after a patch? Median days until half the exposed systems are gone. Needs Shadowserver's scan data.
- **T3 Speed of attack.** How fast are newly disclosed flaws exploited? Median days from publication to the first attack, and the share attacked on or before publication.
- **T4 Old flaws.** Do attackers keep using flaws over a year old? Share of attacks seen by honeypots that target flaws over 12 months old. Needs Shadowserver's honeypot data.
- **T5 Discovery pressure.** Is the number of published flaws rising? Published CVE records in the quarter against the same quarter in earlier years (rejected records excluded).
- **T6 Breaches.** Are breaches and ransomware rising? Ransomware leak-site postings (totals only) and SEC cyber-incident filings per 1,000 companies.
- **T7 AI's share.** How often are AI tools credited with finding flaws? Share of the quarter's CVE records whose credits mention an AI tool or AI lab, with a floor and ceiling.

**The columns.**

- **Question:** the question's number and what is measured.
- **This quarter:** the measured value for the quarter. "Not available" means the data source has not given permission yet (Shadowserver, for T2 and T4).
- **90% interval or range:** how uncertain the value is. A 90% interval means the true value is likely to lie between the two numbers; for the AI share it is the floor (an AI tool named) beside the headline (any AI tool or AI company named). A dash means none applies.
- **Label:** the direction, given only when the registered rule calls it: Improving or Worsening for questions where better and worse are clear, Rising or Falling for the rest, otherwise No clear direction. A label needs two quarters moving the same way against the previous four, so the first labels can appear with the Q1 2027 report. A practice quarter gets no label.

**Quarter:** 2026Q4 (dry run) &nbsp;·&nbsp; **Full report:** [2026Q4-dry-run](reports/2026Q4-dry-run.md) &nbsp;·&nbsp; **Label:** none in a practice quarter.

| Question | This quarter | 90% interval or range | Label |
|---|---|---|---|
| T1 The race: median days from fix to first attack | 6 | 5.5 to 11.5 | simulation |
| T2 Exposure half-life | not available | - | simulation |
| T3 Median days from publication to first attack | 5.5 | 4 to 8 | simulation |
| T3 Share attacked on or before publication | 20% | 14% to 26% | simulation |
| T4 Share of attacks on flaws over a year old | not available | - | simulation |
| T5 Published CVE records, growth on the same quarter last year | 257.6% | - | simulation |
| T6 Ransomware postings in the quarter | 3,244 | - | simulation |
| T6 SEC cyber-incident filings per 1,000 companies | 0.38 | - | simulation |
| T7 Share of CVE records crediting AI (headline) | 1.4% | floor 0.6% (AI tool named) | simulation |

## Every question at a glance

One row per measure and one column per quarter; each cell is coloured by its label once labels begin.

![Scorecard](reports/charts/2026Q4-dry-run-scorecard.png)

## The questions by theme

### The race and the speed of attack (T1, T3)

Whether defenders get fixes out before attackers strike, and how quickly newly published flaws are attacked. A longer gap from fix to attack is good news for defenders; a shorter gap from publication to attack means less time to patch.

![The race and the speed of attack](reports/charts/2026Q4-dry-run-theme-1.png)

### How long flaws stay exposed (T2, T4)

How fast vulnerable systems disappear from the internet after a fix, and how much attack traffic still targets flaws over a year old. Both need Shadowserver's data, which is awaiting permission.

![How long flaws stay exposed](reports/charts/2026Q4-dry-run-theme-2.png)

### How many flaws and breaches (T5, T6)

The pressure on defenders: how many new flaws are published compared with the same quarter in earlier years, and how many ransomware postings and company breach filings appear.

![How many flaws and breaches](reports/charts/2026Q4-dry-run-theme-3.png)

### AI's role (T7)

How often the people credited with finding a flaw mention an AI tool or AI lab: a floor (the tool is named in a clear role), a headline and a ceiling, since credits rarely say how a flaw was found.

![AI's role](reports/charts/2026Q4-dry-run-theme-4.png)

Full report, with every chart and the method: [2026Q4-dry-run](reports/2026Q4-dry-run.md) (PDF beside it).

## AI security tools on GitHub (X25), sweep of 2026-11-25

How many advertised security tools on GitHub use AI, on which kind of model, how fast they are appearing, and what they say they do. Labels describe what a tool says it does, not who uses it or why. Counts are of advertised projects, judged by what each says about itself; some may be renamed copies or malware lures posing as tools (checks for both are being added before the 2027 sweeps).

![2026-11-25-1-ai-use.png](figures/ai_tool_landscape-2026-11-25-1-ai-use.png)

![2026-11-25-3-new-per-month.png](figures/ai_tool_landscape-2026-11-25-3-new-per-month.png)

![2026-11-25-2-tool-types.png](figures/ai_tool_landscape-2026-11-25-2-tool-types.png)

## AI models on Hugging Face (X25), sweep of 2026-11-25

Security-related AI models and apps published on Hugging Face, and, apart from them, models advertised as safety-removed (a floor, from their own names and tags), originals only, by month and by the lab of the model modified. Nothing is downloaded or run; individuals' items are never named by username. Counts are of advertised items, judged by their own names, tags and cards; some may be copies or lures.

![1-new-per-month](figures/ai_tool_landscape-hf-2026-11-25-1-new-per-month.png)

![3-safety-removed-per-month](figures/ai_tool_landscape-hf-2026-11-25-3-safety-removed-per-month.png)

![2-safety-removed-by-lab](figures/ai_tool_landscape-hf-2026-11-25-2-safety-removed-by-lab.png)

## Attacks that used AI (X3 log)

Publicly reported cases where a real attacker used AI against real systems, or an AI under test reached real systems, from organisations' own reports. No victim names are recorded. Evidence of AI use: assessed 51, confirmed 67.

![Attack log](figures/feed_charts-attack-log.png)

**Where the cases come from.** Every case comes from a public report — from AI companies, security firms, or government agencies.

The author finds cases four ways:

- An automated scan of about sixty news feeds (shown below), with each match reviewed by hand
- Web searches in nine languages
- Research done by Claude, then checked against the original report
- Reports the author finds himself

Each case is entered by hand with the same details: who reported it, a link to the report, what the AI did, how the attackers got in, and how strong the evidence of AI use is. Evidence ratings are:

- Confirmed — backed by technical evidence
- Assessed — the reporter's judgement (for example, based on the style of the code)
- Not yet rated — waiting for a check against the original report

The author checks a sample of the ratings each month.

Cases confirmed by a second source are marked, and no case is counted twice. The log only shows attacks that have been made public, not every attack.

## Monthly news feed screen (X3)

Each month about sixty security research, government and news feeds are read for items that mention both AI and an attack; each is then sorted by hand. Shown by site host name only. Items already screened, AI brands used as bait, and political content are set aside automatically before sorting.

![Feed screen 2026-12](figures/feed_charts-feed-screen-2026-12.png)

*2026-12: 71 items from 31 sites; new case 17, second source 16, already logged 2, author's judgement 0, excluded 36.*

![Feed screen 2026-11](figures/feed_charts-feed-screen-2026-11.png)

*2026-11: 68 items from 34 sites; new case 7, second source 16, already logged 14, author's judgement 0, excluded 31.*

![Feed screen 2026-10](figures/feed_charts-feed-screen-2026-10.png)

*2026-10: 65 items from 31 sites; new case 9, second source 9, already logged 5, author's judgement 6, excluded 36.*

**About the feed list.** The screen reads 63 sources: 30 security-company research blogs, 7 government agencies and national response teams, 4 frontier AI labs (2 of them through threat-report pages checked by hand, as they publish no feed), 1 AI-incident database, and 21 news sites used only as leads to the original report. Some are in other languages, including Russian and Japanese. The full list, with how each source was checked, is in [the feed settings](https://github.com/pagagne/internet-security-snapshot/blob/main/config/feeds.yaml). The feeds are one of several routes into the attack log, alongside a fixed web search in nine languages, outside trackers and newsletters. Suggestions for new sources are welcome, through a GitHub issue or the project email; they are judged once a year, at the March review. Any source added is dated, and each route's start date is shown with the counts, so that growth from looking wider is not mistaken for more attacks. <!-- public-figure -->

**Appendix:** the key documents, every data source and the workflow schedule are on the [appendix page](appendix.md).
