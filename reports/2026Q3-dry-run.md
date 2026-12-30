# Internet Security Snapshot: 2026Q3 report (dry-run) — PRACTICE RUN

> **PRACTICE RUN, not a result.** Built end to end from the study's full practice run (2026-11-01T2024Z-2026Q3-dry-run) of a quarter outside the registered study, collected before the quarter ended and with fix dates before the author's hand check, to test the whole flow and the report's design. Real reports start with the pilot (1 Jan 2027) and the first scored quarter (1 Apr 2027).

PDF archive copy: [2026Q3-dry-run.pdf](2026Q3-dry-run.pdf) (simulation; not for citation)

## How the three parts fit together

![Three separate streams](charts/2026Q3-dry-run-flow.png)

The report has three parts that are kept apart and never combined in the scores (author's rule, 31 Oct 2026). **Part 1, the core data,** is scored: public records of flaws, attacks, fixes and breaches answer the seven registered questions (T1-T7) and alone decide the labels. **Part 2, the news feeds,** is exploratory: each month about sixty feeds are read for reports of attacks that used AI, sorted by hand into the AI attack log (X3). **Part 3, the tool and model sweeps,** is exploratory: each month GitHub is searched for security tools and Hugging Face for security-related AI models, counted by how they use AI, what they do and whether safety training was removed (X25). Parts 2 and 3 give context beside the scores and meet Part 1 only in the discussion, never in a label.

## Part 1. Core data: the seven scored questions

### At a glance

Labels (Improving, Worsening, Rising, Falling or No clear direction) are given from Q1 2027 by the registered rule, each with its companion check. None in a practice quarter.

#### The race and the speed of attack

Whether defenders get fixes out before attackers strike, and how quickly newly published flaws are attacked. A longer gap from fix to attack is good news for defenders; a shorter gap from publication to attack means less time to patch.

- **T1 The race: median days from fix to first attack:** 15 (90% interval or range: 7 to 25.6)
- **T3 Median days from publication to first attack:** 8 (90% interval or range: 3.5 to 17.5)
- **T3 Share attacked on or before publication:** 23% (90% interval or range: 16% to 31%)

#### How long flaws stay exposed

How fast vulnerable systems disappear from the internet after a fix, and how much attack traffic still targets flaws over a year old. Both need Shadowserver's data (permission granted; read by hand until its access key arrives).

- **T2 Exposure half-life:** not available
- **T4 Share of attacks on flaws over a year old:** not available

#### How many flaws and breaches

The pressure on defenders: how many new flaws are published compared with the same quarter in earlier years, and how many ransomware postings and company breach filings appear.

- **T5 Published CVE records, growth on the same quarter last year:** 215.2%
- **T6 Ransomware postings in the quarter:** 2,941
- **T6 SEC cyber-incident filings per 1,000 companies:** 1.37

#### AI's role

How often the people credited with finding a flaw mention an AI tool or AI lab: a floor (the tool is named in a clear role), a headline and a ceiling, since credits rarely say how a flaw was found.

- **T7 Share of CVE records crediting AI (headline):** 0.8% (90% interval or range: floor 0.4% (AI tool named))

<sub>All figures in one table:</sub>

| <sub>Question</sub> | <sub>This quarter</sub> | <sub>90% interval or range</sub> | <sub>Label</sub> |
|---|---|---|---|
| <sub>T1 The race: median days from fix to first attack</sub> | <sub>15</sub> | <sub>7 to 25.6</sub> | <sub>simulation</sub> |
| <sub>T2 Exposure half-life</sub> | <sub>not available</sub> | <sub>-</sub> | <sub>simulation</sub> |
| <sub>T3 Median days from publication to first attack</sub> | <sub>8</sub> | <sub>3.5 to 17.5</sub> | <sub>simulation</sub> |
| <sub>T3 Share attacked on or before publication</sub> | <sub>23%</sub> | <sub>16% to 31%</sub> | <sub>simulation</sub> |
| <sub>T4 Share of attacks on flaws over a year old</sub> | <sub>not available</sub> | <sub>-</sub> | <sub>simulation</sub> |
| <sub>T5 Published CVE records, growth on the same quarter last year</sub> | <sub>215.2%</sub> | <sub>-</sub> | <sub>simulation</sub> |
| <sub>T6 Ransomware postings in the quarter</sub> | <sub>2,941</sub> | <sub>-</sub> | <sub>simulation</sub> |
| <sub>T6 SEC cyber-incident filings per 1,000 companies</sub> | <sub>1.37</sub> | <sub>-</sub> | <sub>simulation</sub> |
| <sub>T7 Share of CVE records crediting AI (headline)</sub> | <sub>0.8%</sub> | <sub>floor 0.4% (AI tool named)</sub> | <sub>simulation</sub> |

### T1. The race

*Are defenders closing exposed flaws faster than attackers exploit them?*

Median days from the fix to the first attack, for every flaw first added to CISA's exploited list in the quarter. Larger is better for defenders.

![T1](charts/2026Q3-dry-run-T1.png)

![The race over time](charts/2026Q3-dry-run-T1-race-over-time.png)

*The race over time.* For the 91 newly listed flaws published in the last twelve months: by each week before or after the fix, the share whose CVE had been published and the share already attacked. The gap between the two lines is the defenders' head start. The dashed line is an illustration, not a result: it moves the 50 fix dates not yet verified by hand 10 days earlier, to show how much the picture rests on them.

- Flaws counted: 100; with both dates: 100
- Share attacked before any fix existed (exploratory X10): 22%
- Fix date known only as a range: 30 flaws; attack evidence before the KEV listing: 31 flaws. Using that earlier evidence, the median is at most 5 days and the zero-day share runs from 33% to 81%.

### T2. Exposure half-life

*How fast do vulnerable systems disappear after a patch?*

Median days until half the exposed systems are gone. Needs Shadowserver's exposure data (from Shadowserver's own internet scans; the study does not scan).

![T2](charts/2026Q3-dry-run-T2.png)

### T3. Speed of attack

*How fast are newly disclosed flaws exploited?*

Median days from publication to the first attack, and the share attacked on or before publication.

![T3](charts/2026Q3-dry-run-T3-speed-curve.png)

*Speed of attack.* Each point is the share of newly listed flaws already attacked by that many days before or after the CVE was published; the median alone sits near zero and hides the shape. Earlier quarters in grey.

![When attacks came against the warning](charts/2026Q3-dry-run-T3-warning.png)

Of the 91 newly listed flaws published in the last twelve months, 3 were attacked before their CVE was published (no warning at all), 20 on the day it was published, and 68 after it (26 of them within a week).

### T4. Old flaws

*Do attackers keep using flaws over a year old?*

Share of attacks seen by honeypots that target flaws over 12 months old. Needs Shadowserver's honeypot data.

![T4](charts/2026Q3-dry-run-T4.png)

### T5. Discovery pressure

*Is the number of published flaws rising?*

Published CVE records in the quarter against the same quarter in earlier years (rejected records excluded).

![T5](charts/2026Q3-dry-run-T5.png)

Count check against NVD (flagged above 5%): 2023 -0.1%; 2024 -0.0%; 2025 -0.0%; 2026 -0.0%. Nothing flagged.


Seasonally adjusted level: not computed (no result).

### T6. Breaches

*Are breaches and ransomware rising?*

Ransomware leak-site postings (totals only) and SEC cyber-incident filings per 1,000 companies.

![T6](charts/2026Q3-dry-run-T6.png)

![Ransomware posts per month](charts/2026Q3-dry-run-T6-ransomware-months.png)

Leak-site posts are organisations that ransomware groups name on their own websites to pressure them into paying: claims, not confirmed breaches. Monthly totals from ransomware.live, counted once per group and organisation; no names are kept. The latest month may be partial. Months before July 2026 are background from the study's backfill of ransomware.live totals (data/background), not scored.

Seasonally adjusted ransomware posts per quarter: not computed (no result).

### T7. AI's share

*How often are AI tools credited with finding flaws?*

Share of the quarter's CVE records whose credits mention an AI tool or AI lab, with a floor and ceiling.

![T7](charts/2026Q3-dry-run-T7.png)

Seasonally adjusted AI-credited share, floor (percent): not computed (no result).

Seasonally adjusted AI-credited share, headline (percent): not computed (no result).

#### AI in attacks this quarter (context, never labelled)

- Publicly reported attacks that used AI, reported this quarter (X3): 37; confirmed by technical evidence: 23; got in through a known flaw: 5.
- Listed beside, not counted (no primary report, confirmed by two independent outlets): 3.
- AI systems attacked or misled (prompt injection, AI as the victim; freeze item N3), marked apart: 1; AI under test that reached real systems (evaluation escapes), logged beside: 3.
- A lower bound: only attacks someone made public, from organisations' own reports.
- The supply side: the AI attack-tool sweep (X25) and the curve of capable open-weight models (X12) are in Part 3 and the exploratory measures page.

### Data and checks

- Flaws first added to CISA KEV in the quarter: 100
- Fix dates (frozen bundle): assumed 38, CNA disclosure date 15, Microsoft 12, GitHub 12, OSV fixing commit 6, Cisco 6, Linux kernel 4, dated advisory link 4, Red Hat 2, deps.dev release 1
- Still an assumed fix date (the hand check replaces these): 38
- Whole calendar years of published records: 2023 28,847, 2024 39,924, 2025 48,151


![Where the fix dates came from](charts/2026Q3-dry-run-data-fix-sources.png)

"assumed" fix dates have no source yet; the author's hand check replaces them before the final report.

### Not available yet

- I1: exposure half-life needs Shadowserver scan data (awaiting permission)
- I4: share of attacks on old flaws needs Shadowserver honeypot data (awaiting permission)
- I6: agreement between exploited lists needs VulnCheck and Shadowserver (awaiting permission)

## Part 2. News feeds: attacks that used AI (exploratory)

*Context only: never part of a score or label.* Each month about sixty security research, government and news feeds are read for items that mention both AI and an attack. Each item is then sorted by hand: logged as a new case in the AI attack log (X3), a second source for a case already logged, or excluded (for example, AI only as the bait or the target). Only reports where a real attacker used AI against real systems are logged.

![AI attack log by month](charts/2026Q3-dry-run-x3-attack-log.png)

### The attack log's six questions (2026Q3; exploratory, never labelled)

Cases counted: 37.
1. **The race, case by case:** 9 CVEs named; publication dates found for 2 and fix dates for 2, under the 5 needed for a median.
2. **Known flaws:** 5 of 37 cases got in through a known flaw (14%).
3. **AI-found versus AI-used:** needs the AI-credited CVE list (computed with the quarterly run).
4. **Autonomy and models:** AI agents ran the intrusion in 19 cases (51%); a human approval step: yes 1, no 2, not stated 34; models: closed 10, open-weight 2, both 3, not named 22.
5. **Unreported cases (rough):** outside trackers found 23, the other routes 14, both 0; estimated total about 359 against 37 seen. Rough, because the routes read many of the same reports.
6. **Reporting lag:** median 67.0 days from attack to report, over 16 of 37 cases with a known attack date (11 known only to the month, counted as the 15th).
Two counts (risk R7): 37 cases from all routes; the log began this quarter, so there is no earlier set of routes to compare with yet.

![Feed screen 2026-12](charts/2026Q3-dry-run-x3-feeds-2026-12.png)

**2026-12 (no screen in 2026Q3; the latest month is shown):** 71 items screened, 17 logged as new cases. [Open the clickable list of articles](2026Q3-dry-run-news-2026-12.md).

## Part 3. Tool and model sweeps: GitHub and Hugging Face (exploratory)

*Context only: never part of a score or label.* Each month GitHub is searched for public security tools in several languages. Each advertised tool is counted once by how it uses AI (a hosted closed model, an open-weight or local model, both, or none named) and by what it does. Labels describe what a tool does, not who uses it or why: much attack tooling serves defenders' red teams and the reverse. Tools are counted, never named by their owners' usernames. Counts are of advertised projects, judged by what each says about itself; some may be renamed copies or malware lures posing as tools (checks for both are being added before the 2027 sweeps).

### GitHub: AI security tools

**How the tools use AI** (sweep of 2026-11-25)

![How the tools use AI](charts/2026Q3-dry-run-x25-1-ai-use.png)

**New tools per month** (sweep of 2026-11-25)

![New tools per month](charts/2026Q3-dry-run-x25-3-new-per-month.png)

**What the tools do** (sweep of 2026-11-25)

![What the tools do](charts/2026Q3-dry-run-x25-2-tool-types.png)

**What they target, by group** (sweep of 2026-11-25)

![What they target, by group](charts/2026Q3-dry-run-x25-7-targets-by-group.png)

**Which open-weight models they use** (sweep of 2026-11-25)

![Which open-weight models they use](charts/2026Q3-dry-run-x25-8-open-weight.png)

### Hugging Face: AI models and apps

Hugging Face is where AI models themselves are published, including open-weight models whose safety training has been removed ("uncensored" or "abliterated" variants). The sweep counts originals only (compressed copies of another model are counted once, through the original). Security-related models and apps are shown apart from models advertised as safety-removed, which are mostly general chat models; that label comes from the model's own name and tags, so it is a floor, and a hand-checked sample gives its accuracy. Nothing is downloaded or run; individuals' items are never named by username.

**New security-related models and apps per month (originals)** (sweep of 2026-11-25)

![New security-related models and apps per month (originals)](charts/2026Q3-dry-run-hf-1-new-per-month.png)

**New models advertised as safety-removed per month (originals; a floor)** (sweep of 2026-11-25)

![New models advertised as safety-removed per month (originals; a floor)](charts/2026Q3-dry-run-hf-3-safety-removed-per-month.png)

**Advertised as safety-removed, by the lab of the model modified** (sweep of 2026-11-25)

![Advertised as safety-removed, by the lab of the model modified](charts/2026Q3-dry-run-hf-2-safety-removed-by-lab.png)

## AI and cryptocurrency (exploratory, tagged)

*Context only.* Cases and tools that touch cryptocurrency, picked out by a tag on the logs above rather than a separate measure (author's decision, 1 Nov 2026): AI-run crypto scams and thefts, AI-found smart-contract flaws, and AI tools and models for smart-contract and wallet security on both sides. It may become a measure of its own at the March 2027 review.

- AI attack log: 17 of 119 cases touch cryptocurrency.
- GitHub tools (sweep of 2026-11-25): 143 tagged crypto.
- Hugging Face models and apps (sweep of 2026-11-25): 327 tagged crypto.


## Data sources and credits

The study uses public and permissioned data. Every source whose data it uses is listed here, credited as its terms or its written permission ask; none of them endorses the study or its findings.

**Core data (scored)**

- CVE records: the CVE Program (cve.org), via the CVE List repository. <https://www.cve.org/Legal/TermsOfUse> Copyright © 1999-2026, The MITRE Corporation. CVE and the CVE logo are registered trademarks of The MITRE Corporation. Used under the CVE Program terms of use; CVE records are not altered.
- Vulnerability details: the National Vulnerability Database (NIST). <https://nvd.nist.gov/> This product uses the NVD API but is not endorsed or certified by the NVD.
- Known exploited vulnerabilities: CISA's Known Exploited Vulnerabilities Catalog. <https://www.cisa.gov/known-exploited-vulnerabilities-catalog>
- Exploitation flags and added analysis: CISA Vulnrichment (published in the CVE records). <https://github.com/cisagov/vulnrichment>
- Second exploited list: VulnCheck KEV (community edition). <https://vulncheck.com/kev> (figures from 2026-12-01)
- Exploit likelihood scores: FIRST EPSS (Exploit Prediction Scoring System). <https://www.first.org/epss/>
- Fix dates in part from Red Hat security data, licensed CC BY 4.0. <https://access.redhat.com/security/data>
- Fix dates and version data in part from OSV.dev and deps.dev (each record under its source database's licence). <https://osv.dev/>
- Fix dates in part from the GitHub Advisory Database (reviewed advisories, CC BY 4.0). <https://github.com/advisories>
- Fix dates in part from vendors' own security advisories (Microsoft, Cisco, Palo Alto Networks, Siemens) and Linux kernel fixing commits (git.kernel.org). <https://git.kernel.org/>
- Company breach filings: US Securities and Exchange Commission, EDGAR. <https://www.sec.gov/edgar/search/>
- Source: Ransomware.live <https://www.ransomware.live/>

**Exploratory measures**

- Bot, AI and attack traffic: Cloudflare Radar, data under CC BY-NC 4.0. <https://radar.cloudflare.com/>
- Honeypot activity: SANS Technology Institute, Internet Storm Center, https://isc.sans.edu <https://isc.sans.edu/>
- Data provided by GreyNoise. <https://www.greynoise.io/>
- AI tool and model counts: public data from GitHub and Hugging Face, read through their official APIs; individuals' projects are never named. <https://huggingface.co/>
- AI attack log: every case cites the published report it comes from (security firms, government agencies, platforms); titles and links only.
- DNSSEC and RPKI measurements: APNIC Labs (stats.labs.apnic.net), used with permission; figures as published. <https://stats.labs.apnic.net/> (figures from 2026-12-01)
- Alerts: CERT-FR (ANSSI), under Licence Ouverte 2.0. <https://www.cert.ssi.gouv.fr/>
- Alerts: JPCERT/CC (www.jpcert.or.jp). <https://www.jpcert.or.jp/>
- Alerts: BSI (Germany) and KrCERT/CC (Korea), each alert cited by title, date and link. <https://www.bsi.bund.de/>
- Health-sector breaches: US Department of Health and Human Services, Office for Civil Rights breach portal (counts only). <https://ocrportal.hhs.gov/ocr/breach/>
- Data breach trends: Information Commissioner's Office, under the Open Government Licence v3.0. <https://ico.org.uk/>
- Breach report counts: Personal Information Protection Commission, Japan (個人情報保護委員会), quarterly reports on breach reports, processed by the study (Public Data License 1.0). <https://www.ppc.go.jp/>
- Office of the Australian Information Commissioner website - www.oaic.gov.au (CC BY 4.0). <https://www.oaic.gov.au/>
- Breach notification counts: Singapore's Personal Data Protection Commission and ENISA (EU Agency for Cybersecurity) published reports, each cited by title and link. <https://www.enisa.europa.eu/>

## About this report

Run: 2026Q3, dry-run. Source: 2026-11-01T2024Z-2026Q3-dry-run. Method: the pre-registration (OSF DOI 10.17605/OSF.IO/3XT82) and docs/EVALUATION_FLOW.md. This page is frozen once published; corrections are added as dated notes.
