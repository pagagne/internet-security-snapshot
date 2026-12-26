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

## Where the study stands

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/timeline-dark.png"><img alt="Study timeline" src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/timeline.png"></picture>

*Drawn daily from the study calendar (docs/schedule/schedule.yaml): ticks are done, the dashed line is today.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/news-dark.svg">
  <img alt="Latest and next milestone of the study, from its calendar" src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/run-reports/landing/news-light.svg">
</picture>

## What this project is about

The Internet Security Snapshot measures, every quarter through 2027, whether defenders are fixing internet-facing software flaws faster than attackers start exploiting them, and how AI is changing that race. It uses free public data only, on a plan registered in advance, so the results cannot be bent to fit a story.

**How to read it.** The banner at the top shows whether each core data source answered today. The timeline under it shows where the study stands, and the line under that what happened last and what comes next. After this introduction, a dated timeline lays out each step from the first test runs to the first scored quarter. The mission follows, then the data and method the study uses, how its four tracks and the exploratory measures work, and the rings, which show how much of the data the study needs is already collected. The latest results have their own page, linked here, with every question explained and a scorecard; each quarter's provisional and final report is kept as its own page and PDF. A result is labelled Improving, Worsening, Rising or Falling only when the registered rule says so; a label is never proof of a cause, including AI.

## Timeline: from the first test runs to the first scored quarter

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/diagrams/dated_flow-dark.svg"><img src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/diagrams/dated_flow.svg" width="680" alt="Dated data flow: collect, hand check, publish and the two locks, December 2026 to May 2027"></picture>

The chart has four lanes, running across the months:

- **Collect:** when the data is collected.
- **Hand check:** when the author checks it by hand.
- **Publish:** when results are published.
- **Locks:** the core freeze on 29 December, after which the scored rules cannot change, and the document lock on 17 February.

Every date is drawn from the study's schedule and moves with it; solid marks are done, open marks are still to come. More: [`docs/LOCK_READINESS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/LOCK_READINESS.md).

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
[the feed list](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/FEEDS.md).

Details, with diagrams and each track's current status: [How it works](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/HOW_IT_WORKS.md).

## Data coverage: what the study collects so far

Two rings, kept apart and never combined. Each slice is one kind of data the study needs; a slice
is coloured only when a quarterly pull or a sweep actually collects that data, and gray while it
is still missing. A slice's size is how many measures in its ring the data feeds, and the number
in the middle is the share of the ring that is collected.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/landing/coverage-core-dark.svg">
  <img alt="Core data: coloured slices are collected, gray slices are still missing" src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/landing/coverage-core-light.svg">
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
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/landing/coverage-exploratory-dark.svg">
  <img alt="Exploratory data: coloured slices are collected, gray slices are still missing" src="https://raw.githubusercontent.com/pagagne/internet-security-snapshot/main/docs/landing/coverage-exploratory-light.svg">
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

**Standard operating procedure:** [`docs/SOP_MANUAL_RUNS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/SOP_MANUAL_RUNS.md), how
every workflow is run, checked and recovered. The banner is redrawn daily by the Source status
workflow; the rings come from `config/coverage.yaml` (`docs/WORKFLOWS.md`, section 15).

## Latest results

**Latest results: 2026 Q4 dry run** (PRACTICE RUN until the pilot report, 1 Jan 2027). Every question, explained, with the scorecard and charts, on the [results page](results.md).

## How the study keeps itself honest: its working rules

Six rules decide how every number on these pages is collected and reported. They were fixed before the first data came in, so that the results cannot be bent to fit a story.

- **Free, open data only, and no guessing.** Every source is free to use and every tool runs on free services, so anyone can repeat the work without a budget. When a source is missing or late, the gap is shown as "not available"; nothing is estimated or filled in to make a chart look complete.
- **Rates, not raw counts.** A count on its own can rise just because more is being watched. Each measure is therefore a share of something stated (for example, flaws exploited out of all flaws published that quarter), so quarters can be compared fairly.
- **Frozen data, numbers anyone can rebuild.** On collection day an exact copy of each source is saved with a checksum, a digital fingerprint that shows if a file was later changed. One command rebuilds every published number from those copies, so any reader can check the arithmetic.
- **Every question, every quarter.** The seven tracking questions were registered in advance. All seven are reported each quarter whether the answer is interesting, dull or unwelcome, so good news is not shown while bad news is quietly dropped.
- **Watch, never touch.** The study does not scan anyone's computers, test or exploit any flaw, collect data about individual machines, or name the victims of attacks. It only reads what others have already published.
- **Private by design.** Data a provider has not yet allowed us to publish, and personal details, never appear in the public repository or its run outputs. They are kept in a private backup, and an automatic scan on every change and every day checks that nothing slips through ([`docs/OPERATIONS.md`](docs/OPERATIONS.md), "Private by design").

Every change to the registered plan since 20 October 2026 is dated and explained in the [deviations log](prereg/DEVIATIONS.md).

## Volunteer roles: help keep the study honest

Two unpaid, fully remote roles check that the work is sound. None needs programming. Apply by
email to [internetsecuritysnapshot@gmail.com](mailto:internetsecuritysnapshot@gmail.com) with the
role's name in the subject line and a few lines about yourself.

- **Pilot witness** (filled: applications closed 2 December 2026; a team of two began on
  5 December). Independent observers of the study's trial run: from the public logs and results
  they check that the first real collection (1 January) ran as planned and that the rules were
  locked before it, with the mid-December test run as optional practice, and each writes a short
  note by 5 February 2027. Details:
  [`docs/reviewer/PILOT_WITNESS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/reviewer/PILOT_WITNESS.md); their guide is on the
  [website](https://pagagne.github.io/internet-security-snapshot/witness/).
- **Independent reviewer** (applications 4 January to 15 February 2027). The study's outside
  check: in April 2027, recompute three headline figures with guided worksheets and write a two-
  to five-page review, published as written. About 15 to 19 hours over 14 months. Details:
  [`docs/reviewer/INVITATION.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/reviewer/INVITATION.md).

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
Third-party data keeps its own terms; see [`docs/PERMISSIONS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/PERMISSIONS.md).

**Appendix:** the key documents, every data source and the workflow schedule are on the [appendix page](appendix.md).
