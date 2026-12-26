# Internet Security Snapshot

**Website:** [pagagne.github.io/internet-security-snapshot](https://pagagne.github.io/internet-security-snapshot/): this same page as a website, easy to read on a phone, plus run health, the pilot witness guide and the Reviewer's Desk. This repository holds the code, the plan and the evidence.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/banner-dark.svg">
  <img alt="Core data sources: green answered today's check, red error, a dot marks a result at the last quarterly pull (sources not contacted daily), outlined awaiting access" src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/banner-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/countdown-dark.svg">
  <img alt="The next study run: days to go, start time and how long it lasts; while a run is under way, its progress from collection to the final report. Redrawn daily from the study calendar" src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/countdown-light.svg">
</picture>

## Timeline: from the first test runs to the first scored quarter

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/dated_flow-dark.svg"><img src="docs/diagrams/dated_flow.svg" width="680" alt="Dated data flow: collect, hand check, publish and the two locks, December 2026 to May 2027"></picture>

The chart has four lanes, running across the months:

- **Collect:** when the data is collected.
- **Hand check:** when the author checks it by hand.
- **Publish:** when results are published.
- **Locks:** the core freeze on 29 December, after which the scored rules cannot change, and the document lock on 17 February.

Every date is drawn from the study's schedule and moves with it; solid marks are done, open marks are still to come. More: [`docs/LOCK_READINESS.md`](docs/LOCK_READINESS.md).

## Mission

Artificial intelligence has officially entered the cybersecurity fight. No one can say exactly
when it started, but 2026 unleashed an [unprecedented wave of global data breaches](https://www.verizon.com/about/news/breach-industry-wide-dbir-finds)
and [AI-driven attacks](https://newsroom.ibm.com/2026-07-29-ibm-study-one-in-four-malicious-breaches-are-ai-enabled,-costing-companies-6-million-on-average),
and [experts warn](https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027) that 2027
will escalate even faster and at a much greater scale.

The mission is to measure the internet's vulnerability lifecycle and plot the cybersecurity
shift quarter by quarter, using free, public reporting services from the US and around the world.
The Internet Security Snapshot tracks the health of internet security through 2027. Every
quarter it answers one critical question: are defenders closing internet-exposed flaws faster
than attackers can exploit them, and how is AI changing the race?

At its core, it answers using only free, public data, under a plan pre-registered with the Open
Science Framework (OSF, DOI [10.17605/OSF.IO/3XT82](https://doi.org/10.17605/OSF.IO/3XT82),
20 October 2026), so the findings cannot be shaped to fit a conclusion.

## What the study uses: data and method

<!-- datasets:start -->
The study tracks ten core datasets. Eight are collected now:

1. **Flaw records:** public records of software flaws, from CVE.org and NVD, plus CISA's Vulnrichment analysis.
2. **Known-exploited flaws:** flaws confirmed as attacked in the wild, from CISA's Known Exploited Vulnerabilities (KEV) catalog.
3. **Exploit likelihood:** daily exploitation-probability scores, from EPSS.
4. **Fix dates:** when vendors released fixes, from vendor advisories.
5. **Ransomware postings:** victim claims on leak sites, counted only (no victim names), from ransomware.live (with written permission, 27 October 2026).
6. **Breach filings:** material cybersecurity incidents disclosed by companies, from SEC filings.
7. **AI credits:** AI tools credited in flaw records.
8. **Exploited flaws, second source:** independent exploitation evidence, from VulnCheck (with written permission, 11 November 2026).

Two are not collected automatically yet (why is listed under the rings below):

9. **Exposure data:** how many internet systems are still exposed to a flaw, from Shadowserver's own internet scans (the study itself does not scan).
10. **Honeypot hits:** real-world attack observations, from Shadowserver's honeypots.
<!-- datasets:end -->

**Yearly cross-check:** exposure counts from an outside internet-scanning service (Censys) for the exposure reference; the study does not scan. Censys declined research access on 10 Nov 2026; the author decides at the 15 March 2027 review whether to reapply, license it, or drop it.

**International views (exploratory):** national alerts on actively exploited flaws from France
(CERT-FR), Japan (JPCERT/CC), Germany (BSI) and Korea (KrCERT/CC); routing security by country
from APNIC Labs (with written permission, 1 November 2026); regional splits of web traffic and
ransomware postings; and data-breach notifications from the UK (ICO), Australia (OAIC),
Singapore (PDPC) and the EU (ENISA).

Each quarter, an automatic GitHub job freezes an exact copy of the data, the author checks by
hand what automation cannot judge, and the seven pre-registered questions are reported: a
provisional evaluation on the 1st of January, April, July and October, and a final one a month
later. Q4 2026 is a labelled pilot; Q1 2027 is the first scored quarter. Additional context comes
from news reporting, internet traffic data from Cloudflare Radar, attack sightings from GreyNoise
(with permission, 17 November 2026) and the SANS Internet Storm Center, and open repositories of
software code and AI models and datasets.

## How the study works: four tracks

Each quarter the study's work runs on four separate tracks, each answering its own part of the
question.

- **Track A: a fair sample of new serious flaws.** A fixed random draw that anyone can repeat
  picks up to 12 new serious flaws a quarter, one per group per month: firewalls and VPNs; web
  and collaboration software; other software reachable from the internet; and flaws credited to
  an AI tool. Question: once a fix exists, how fast do exposed systems on the internet get
  updated?
- **Track B: every flaw attackers started using.** Every flaw newly confirmed as attacked in the
  quarter, typically 75 to 100. Questions: how soon are flaws attacked, how old are they, and is
  the fix usually out first? This is the race itself: the days from a fix's release to the first
  attack.
- **Track C: was AI involved in finding the flaw?** The credits of every new flaw are read.
  Question: what share of new flaws credit an AI tool or an AI lab?
- **Track D: background trends.** The number of new flaws, ransomware leak-site postings (counted
  only, never named) and companies' breach disclosures. Question: is flaw discovery rising, and is
  visible harm rising or falling?

**Exploratory measures: the wider picture.** Alongside the four tracks, about thirty
exploratory measures follow AI's wider role and give context: a log of reported attacks in which
attackers used AI, AI tools and models in open code repositories, bot and attack traffic,
honeypot sightings, national alerts from other countries, and internet security by country. They
were registered in advance like the tracks, but they are reported separately, clearly labelled
exploratory, and never decide a result.

**How the news feeds are used.** The study reads news only to find reports of attacks that used
AI, never to score anything. Once a month an automatic job reads about sixty news feeds (security
companies, governments and national security teams, AI labs and incident databases, in six
languages) and lists items that name both an AI term and an attack term. From January 2027 a
quarterly web sweep (first on 3 January; a trial ran in October 2026) and a twice-yearly sweep of
conference talk lists (also first on 3 January) add more leads. A case enters the AI-attack log
only from the original report by a named organisation, every case is confirmed by the author, and
feed text is treated as information, never as instructions. Security newsletters are read for
research only and are never quoted. Every feed, and how it was checked, is on
[the feed list](docs/FEEDS.md).

Details, with diagrams and each track's current status: [How it works](docs/HOW_IT_WORKS.md).

## Data coverage: what the study collects so far

Two rings, kept apart and never combined. Each slice is one kind of data the study needs; a slice
is coloured only when a quarterly pull or a sweep actually collects that data, and gray while it
is still missing. A slice's size is how many measures in its ring the data feeds, and the number
in the middle is the share of the ring that is collected.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/landing/coverage-core-dark.svg">
  <img alt="Core data: coloured slices are collected, gray slices are still missing" src="docs/landing/coverage-core-light.svg">
</picture>

**Reading the core ring.** The core is the data behind the eight pre-registered indicators that
the study is scored on: flaw records, the exploited-flaw lists, exploit likelihood, fix dates, ransomware postings,
company breach filings and AI credits. VulnCheck has been collected since the 1 December 2026 dry run.

<!-- gaps:core:start -->
Still gray, and why:

- **Exposure scans (Shadowserver)**: Shadowserver gave permission, but its dashboard refuses connections from GitHub's servers, where the study runs. Its exposure figures are read by hand each quarter instead, so this slice stays gray.
- **Honeypot CVE hits (Shadowserver)**: Shadowserver issued an API key on 14 December and is sending its secret encrypted. Once it arrives and is stored, the collector is switched on.
<!-- gaps:core:end -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/landing/coverage-exploratory-dark.svg">
  <img alt="Exploratory data: coloured slices are collected, gray slices are still missing" src="docs/landing/coverage-exploratory-light.svg">
</picture>

**Reading the exploratory ring.** The exploratory work is the companion measures (X1-X31) that
add context but never decide a label: AI attack campaigns, AI tools on GitHub and Hugging Face,
bot traffic, honeypot activity, views from other countries and more. Data used by both rings,
such as flaw records, appears in both.

<!-- gaps:exploratory:start -->
Still gray, and why:

- **Web patch adoption (HTTP Archive)**: HTTP Archive records the needed software versions (tested in October) and the study's BigQuery access works (set up 29 October); the quarterly reading is built (26 December) and runs first on 4 January; the slice turns blue after that first run.
- **Breaches outside the US, HHS**: Both lists refuse automated readers, so they are saved by hand once a quarter from January 2027 (US health breaches from HHS, UK figures from the ICO; steps in the hand-check guide); the slice turns blue after the first quarter's files arrive.
- **Patch adoption (deps.dev)**: Two trial runs worked; a quarterly reading now starts on 4 January (built 26 December). It covers only the few exploited flaws in open-source packages, so each report gives the count; the slice turns blue after the first run.
- **AI servers: attacks and exposure**: Half collected: attack traffic against AI products comes in every week from GreyNoise (111 AI-product tags tracked, since 18 Nov 2026). Still missing: how many AI servers are exposed on the internet, which needs exposure data the study cannot collect yet (Shadowserver, read by hand each quarter, lists no AI-server category so far; Censys has not granted access).
<!-- gaps:exploratory:end -->

**How the rings change.** The rings are redrawn whenever `config/coverage.yaml` changes. A slice turns
from gray to colour when its data starts arriving (for example, when Shadowserver or VulnCheck
grant permission and their collectors run), and back to gray if a source stops or is withdrawn.
A slice grows when a new measure starts using that data and shrinks when one is retired, and new
kinds of data join as new slices. So the middle numbers rise as the study fills its gaps, and drop
if a source is lost. The banner above tells the day-to-day story: whether each core source
answered today. Dated copies of the pictures, with what changed between them, are kept at the
cutover, the pilot run and every quarterly run:
[what changed](https://github.com/pagagne/internet-security-snapshot/blob/run-reports/landing/CHANGES.md).

**Standard operating procedure:** [`docs/SOP_MANUAL_RUNS.md`](docs/SOP_MANUAL_RUNS.md), how
every workflow is run, checked and recovered. The banner is redrawn daily by the Source status
workflow; the rings come from `config/coverage.yaml` (`docs/WORKFLOWS.md`, section 15).

## Key documents

- **How it works (plain-language overview with diagrams):** [`docs/HOW_IT_WORKS.md`](docs/HOW_IT_WORKS.md)
- **Pre-registration:** [`prereg/PREREGISTRATION.md`](prereg/PREREGISTRATION.md)
  (v1.0, tag `prereg-v1.0`), registered on OSF on 20 October 2026:
  [doi.org/10.17605/OSF.IO/3XT82](https://doi.org/10.17605/OSF.IO/3XT82)
  (project: [osf.io/3smuq](https://osf.io/3smuq))
- **Deviations log:** [`prereg/DEVIATIONS.md`](prereg/DEVIATIONS.md)
- **Change policy:** [`docs/CHANGE_POLICY.md`](docs/CHANGE_POLICY.md): a locked core
  (baseline `core-v1.1`, checksums in `prereg/LOCKED.yaml`) and an exploratory add-on
  layer (`config/exploratory.yaml`) that never decides a label
- **Hand checks:** criteria in [`docs/HAND_CHECK.md`](docs/HAND_CHECK.md); the author works
  through them in the Hand Check app (user guide kept privately)
- **Cohort rules:** [`config/cohort_rules.yaml`](config/cohort_rules.yaml),
  [`config/ai_credit_terms.yaml`](config/ai_credit_terms.yaml),
  [`config/root_cause_map.yaml`](config/root_cause_map.yaml)

## Data sources

Status as of 17 Dec 2026. Terms, requests and replies are logged in
[`docs/PERMISSIONS.md`](docs/PERMISSIONS.md); this table is updated with it. "Core" sources feed
the pre-registered measures; "exploratory" ones are reported separately and never decide a label
([`config/exploratory.yaml`](config/exploratory.yaml)).

### In use: free and public (ransomware.live with written permission)

| Source | What it gives the study | Role |
|---|---|---|
| CVE.org records (CVEProject/cvelistV5) | New flaws (T5), finder credits for AI involvement (T7), cohort dates and bug types | Core |
| CISA Known Exploited Vulnerabilities (KEV) | First-attack dates for the race (T1a), time to exploitation (T3), age of exploited flaws (T4) | Core |
| CISA Vulnrichment | CISA's "active exploitation" flag; bug type and severity where the CVE record lacks them | Core |
| NVD API 2.0 | Severity, bug type and product matching (fallback) | Core |
| FIRST EPSS | Daily exploitation-likelihood scores | Context |
| SEC EDGAR | Breach filings, 8-K Item 1.05 (T6b) | Core |
| Cloudflare Radar | Internet-wide attack and traffic trends | Context |
| Vendor advisories: about a dozen read automatically (Microsoft, Cisco, Palo Alto, Red Hat, Siemens, Linux kernel, GitHub and OSV, deps.dev); every other vendor's advisory checked by hand | Fix dates for the race | Core |
| Exploit-DB, Metasploit, Nuclei, GitHub | Dates public exploit code appeared (not yet collected) | Core (cohort), exploratory (X7, planned) |
| Linux kernel commits | Fix dates for Linux flaws (in use since 29 Oct 2026) | Core (fix-date pre-fill) |
| Google Project Zero "0day In the Wild" | Independent check of the zero-day share (not yet collected) | Exploratory (X15, planned) |
| SANS Internet Storm Center web honeypot | Attack activity by category, monthly, aggregates only | Exploratory, context (X14) |
| deps.dev and OSV | Fix dates for the race (in use since 1 Nov 2026); patch adoption for open-source packages (planned) | Core (fix dates), exploratory (X16) |
| HTTP Archive and WordPress.org statistics | Patch adoption on websites (planned) | Exploratory (X27) |
| HHS OCR breach register | Health-sector hacking breaches, quarterly counts | Exploratory (X17) |
| [ransomware.live](https://www.ransomware.live) (with permission, 27 Oct 2026) | Ransomware leak-site postings, aggregate counts only, credited (T6a) | Core |

### Sources that need permission or access

| Source | What it would give the study | Request | Status |
|---|---|---|---|
| Shadowserver | Exposure series (T1b, T2) and honeypot attack statistics (T1, T3, T4) | Asked 20 Oct 2026 | <!-- status:shadowserver -->Granted<!-- /status --> 29 Nov 2026 (download by script for the study, non-commercial; cite Shadowserver); the dashboard refuses GitHub's servers, so a route was asked for on 3 Dec; an API key was issued 14 Dec and its secret follows the author's PGP key; read by hand for the pilot if not working by 22 Dec |
| VulnCheck KEV (community) | Earlier exploitation dates (T1, T3); agreement checks | Asked 20 Oct 2026 | <!-- status:vulncheck -->Granted<!-- /status --> 11 Nov 2026 (attribution only); derived figures credited "VulnCheck KEV", entries not republished |
| Censys | Internet exposure counts (T1b, T2) and the annual check | Applied 28 Oct 2026 | Declined 10 Nov 2026; revised request 29 Nov, no reply (may not have arrived); resent on the original ticket 19 Dec 2026, awaiting reply |
| GreyNoise | Attack activity by CVE (exploratory) | Requested 29 Oct 2026 | Granted 17 Nov 2026 (research access, non-commercial, credited "Data provided by GreyNoise"); weekly and quarterly uses agreed 18 and 19 Nov |
| CrowdSec | Exploitation timelines by CVE (exploratory) | Requested 29 Oct 2026 | Awaiting reply; follow-ups <!-- date:permission-follow-ups-exploratory -->13 Nov<!-- /date --> and 19 Dec |

Each source above has an on/off switch in [`config/sources.yaml`](config/sources.yaml); nothing derived
from one is published until its permission is granted.

### Views beyond the US (added 26 Oct 2026; exploratory)

| Source | What it would give the study | Role |
|---|---|---|
| CERT-FR, JPCERT/CC, BSI, KrCERT/CC alerts | Other countries' active-exploitation alerts, compared with CISA KEV | Exploratory (X19) |
| APNIC Labs (written permission 1 Nov 2026; RIPE NCC not used, its terms forbid redistribution) | DNSSEC validation and RPKI route checking by country | Exploratory (X20); collector built 19 Nov 2026, first collection on the 1 Dec dry run |
| Cloudflare Radar and ransomware.live by region | Attack, bot and ransomware trends by world region | Exploratory (X21) |
| UK ICO, OAIC, PDPC, ENISA | Data-breach notifications outside the US | Exploratory (X22) |
| Quarterly web sweep, nine languages | AI-run attack reports outside the usual channels | Exploratory (X3) |

A source without a written yes by the <!-- date:freeze-session -->22 Dec 2026<!-- /date --> decision session runs without it for the
Q4 2026 pilot; a later yes is switched on at the next quarter's run. Gaps are never filled by
estimation.

<!-- credits:start -->
### Credits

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
- Office of the Australian Information Commissioner website - www.oaic.gov.au (CC BY 4.0). <https://www.oaic.gov.au/>
- Breach notification counts: Singapore's Personal Data Protection Commission and ENISA (EU Agency for Cybersecurity) published reports, each cited by title and link. <https://www.enisa.europa.eu/>
<!-- credits:end -->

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
| 24 Dec 2026 | Landing page and results page live, showing the labelled practice run (Publish results) |
| 29 Dec 2026 | Final core freeze: tag core-v1.2, OSF update |
| 1 Jan / 1 Feb 2027 | Q4 2026 pilot: provisional / final |
| 1 Mar 2027 | External reviewer confirmed (decision item 17) |
| 15 Mar 2027, then yearly | Annual review and change window; annual check of free numbers from March 2028 |
| 1 Apr / 1 May 2027 | Q1 2027, first scored (confirmatory) quarter: provisional / final, with the external review published beside the final |
| 3-28 Apr 2027 | Independent external review of the Q1 2027 provisional report |
| 1 Feb 2028 | Q4 2027 final: last quarter of the first year |
| 1 Apr 2028 | 2027 closing re-run with full follow-up |
<!-- schedule:end -->

## Workflow schedule

The study runs on GitHub workflows: automatic jobs that collect, check, back up and publish.

<!-- workflows:begin -->
<!-- Generated from .github/workflows/*.yml by python -m snapshot.workflows build; do not edit here. -->
| Workflow | Timer | Also runs |
|---|---|---|
| Backup to Google Drive | the 3rd of each month at 10:17 UTC; Sundays at 10:17 UTC | Run button |
| BigQuery check | no timer | started by the Schedule workflow or Claude |
| Checks | no timer | after changes to main, on pull requests, Run button |
| Diagrams | no timer | after changes to main, Run button |
| Feed screen | the 5th of each month at 08:41 UTC | started by the Schedule workflow or Claude |
| GreyNoise collection | 2nd Jan/Apr/Jul/Oct at 14:23 UTC; Sundays at 14:23 UTC | started by the Schedule workflow or Claude |
| Honeypot capture | the 2nd of each month at 09:43 UTC | started by the Schedule workflow or Claude |
| Landing snapshot | no timer | started by the Schedule workflow or Claude, Run button |
| Manual publish (private) | no timer | after changes to main, started by the Schedule workflow or Claude, Run button |
| Website | no timer | after changes to main, Run button |
| Privacy scan | daily at 21:13 UTC; daily at 23:51 UTC | Run button |
| Publish results | no timer | Run button |
| Quarterly pull | 1st Jan/Apr/Jul/Oct at 06:00 UTC; 1st Feb/May/Aug/Nov at 06:00 UTC | started by the Schedule workflow or Claude |
| Rebuild check | the 10th of each month at 07:17 UTC | Run button |
| Research probe | no timer | started by the Schedule workflow or Claude |
| Schedule | daily at 15:37 UTC; daily at 20:07 UTC; daily at 21:23 UTC; daily at 22:37 UTC; daily at 23:43 UTC | Run button |
| Source status | daily at 21:47 UTC | started by the Schedule workflow or Claude |
| Source watch | Wednesdays at 13:17 UTC | started by the Schedule workflow or Claude |

Details for each workflow: [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md). Dates for scheduled runs without a timer (dry runs, sweeps, landing snapshots) are in the study calendar ([`docs/ANNUAL_PLAN.md`](docs/ANNUAL_PLAN.md)).
<!-- workflows:end -->

## Principles

- Free data and free infrastructure only; nothing is estimated to fill a gap.
- Rates with stated denominators, not raw counts.
- Raw inputs frozen with checksums; every published number reproducible with one command.
- All seven tracking questions reported every quarter, whatever the result.
- No scanning, no exploitation, no host-level data, no victim names.
- Private by design: data a provider has not yet allowed us to publish, and personal details,
  never appear in this repository or its public run outputs. They are kept in a private backup
  (setup notes kept privately); a scan on every change and every day checks this
  ([`docs/OPERATIONS.md`](docs/OPERATIONS.md), "Private by design").

## Volunteer roles: help keep the study honest

Two unpaid, fully remote roles check that the work is sound. None needs programming. Apply by
email to [internetsecuritysnapshot@gmail.com](mailto:internetsecuritysnapshot@gmail.com) with the
role's name in the subject line and a few lines about yourself.

- **Pilot witness** (filled: applications closed 2 December 2026; a team of two began on
  5 December). Independent observers of the study's trial run: from the public logs and results
  they check that the first real collection (1 January) ran as planned and that the rules were
  locked before it, with the mid-December test run as optional practice, and each writes a short
  note by 5 February 2027. Details:
  [`docs/reviewer/PILOT_WITNESS.md`](docs/reviewer/PILOT_WITNESS.md); their guide is on the
  [website](https://pagagne.github.io/internet-security-snapshot/witness/).
- **Independent reviewer** (applications 4 January to 15 February 2027). The study's outside
  check: in April 2027, recompute three headline figures with guided worksheets and write a two-
  to five-page review, published as written. About 15 to 19 hours over 14 months. Details:
  [`docs/reviewer/INVITATION.md`](docs/reviewer/INVITATION.md).

The pilot witnesses and the independent reviewer are always different people, so the reviewer
starts fresh.

## About the author

<img src="https://github.com/pagagne.png?size=160" alt="Paul A. Gagne" width="110" align="left" style="margin-right:12px">

**Paul A. Gagne** retired from the U.S. Navy after 20 years as a quartermaster (Petty Officer
Second Class). From 2005 to 2009 he worked in Baghdad as an IT contractor supporting the U.S.
Army Corps of Engineers and the U.S. Embassy, and he later retired from the SANS Institute, where
he was a systems administrator on the operations team. He holds an associate degree in applied
science (chemical technology) from the Community College of Rhode Island and has more than 30
years in IT. He now runs the Internet Security Snapshot, a free, independent study of how quickly
software flaws are fixed compared with how quickly attackers exploit them, and how AI is changing
that race.

<br clear="left">

## AI involvement and conflict of interest

Code and draft evaluations are written with Claude, an AI model made by Anthropic.
Anthropic is named in the report this study grew from. Safeguards: the frozen
pre-registration, public code, the author's approval of every release, and an external
reviewer for the first confirmatory quarter.

## Licence

Code: MIT (see `LICENSE`). Documentation and the study's own derived data: CC BY 4.0.
Third-party data keeps its own terms; see [`docs/PERMISSIONS.md`](docs/PERMISSIONS.md).
