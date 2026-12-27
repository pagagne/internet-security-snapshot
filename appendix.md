# Appendix: documents, data sources and workflows

*Updated 27 Dec 2026*

[Back to the landing page](README.md) · [Results page](results.md)

## Key documents

- **How it works (plain-language overview with diagrams):** [`docs/HOW_IT_WORKS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/HOW_IT_WORKS.md)
- **Pre-registration:** [`prereg/PREREGISTRATION.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/prereg/PREREGISTRATION.md)
  (v1.0, tag `prereg-v1.0`), registered on OSF on 20 October 2026:
  [doi.org/10.17605/OSF.IO/3XT82](https://doi.org/10.17605/OSF.IO/3XT82)
  (project: [osf.io/3smuq](https://osf.io/3smuq))
- **Deviations log:** [`prereg/DEVIATIONS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/prereg/DEVIATIONS.md)
- **Change policy:** [`docs/CHANGE_POLICY.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/CHANGE_POLICY.md): a locked core
  (baseline `core-v1.1`, checksums in `prereg/LOCKED.yaml`) and an exploratory add-on
  layer (`config/exploratory.yaml`) that never decides a label
- **Hand checks:** criteria in [`docs/HAND_CHECK.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/HAND_CHECK.md); the author works
  through them in the Hand Check app (user guide kept privately)
- **Cohort rules:** [`config/cohort_rules.yaml`](https://github.com/pagagne/internet-security-snapshot/blob/main/config/cohort_rules.yaml),
  [`config/ai_credit_terms.yaml`](https://github.com/pagagne/internet-security-snapshot/blob/main/config/ai_credit_terms.yaml),
  [`config/root_cause_map.yaml`](https://github.com/pagagne/internet-security-snapshot/blob/main/config/root_cause_map.yaml)

## Data sources

Status as of 17 Dec 2026. Terms, requests and replies are logged in
[`docs/PERMISSIONS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/PERMISSIONS.md); this table is updated with it. "Core" sources feed
the pre-registered measures; "exploratory" ones are reported separately and never decide a label
([`config/exploratory.yaml`](https://github.com/pagagne/internet-security-snapshot/blob/main/config/exploratory.yaml)).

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

Each source above has an on/off switch in [`config/sources.yaml`](https://github.com/pagagne/internet-security-snapshot/blob/main/config/sources.yaml); nothing derived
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
- Breach report counts: Personal Information Protection Commission, Japan (個人情報保護委員会), quarterly reports on breach reports, processed by the study (Public Data License 1.0). <https://www.ppc.go.jp/>
- Office of the Australian Information Commissioner website - www.oaic.gov.au (CC BY 4.0). <https://www.oaic.gov.au/>
- Breach notification counts: Singapore's Personal Data Protection Commission and ENISA (EU Agency for Cybersecurity) published reports, each cited by title and link. <https://www.enisa.europa.eu/>
<!-- credits:end -->

## Workflow schedule

The study runs on GitHub workflows: automatic jobs that collect, check, back up and publish.

<!-- workflows:begin -->
<!-- Generated from .github/workflows/*.yml by python -m snapshot.workflows build; do not edit here. -->
| Workflow | Timer | Also runs |
|---|---|---|
| Backup to Google Drive | the 3rd of each month at 10:17 UTC; Sundays at 10:17 UTC | Run button |
| BigQuery check | no timer | started by the Schedule workflow or Claude |
| Checks | daily at 11:17 UTC | after changes to main, on pull requests, Run button |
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

Details for each workflow: [`docs/WORKFLOWS.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/WORKFLOWS.md). Dates for scheduled runs without a timer (dry runs, sweeps, landing snapshots) are in the study calendar ([`docs/ANNUAL_PLAN.md`](https://github.com/pagagne/internet-security-snapshot/blob/main/docs/ANNUAL_PLAN.md)).
<!-- workflows:end -->
