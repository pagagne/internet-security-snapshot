# Data permissions log (updated 23 Dec 2026)

Requests to data providers to confirm that this free, non-commercial project may publish
derived results from their data. Any source that declines is dropped and the change is
logged in `prereg/DEVIATIONS.md`. A source without a written yes by the 21 December 2026 decision session runs
without it for the Q4 2026 pilot (decision item 16); a later yes is switched on at the next quarter's run.

The switches are in `config/sources.yaml` (permission, collect, publish per source). When a
status below changes, change the matching switch in the same commit; a test checks the two agree.

| Source | Asked | Channel | Reference | What was asked | Status | Reply |
|---|---|---|---|---|---|---|
| ransomware.live | 2026-10-20 | Support form ("Other") | Ticket #3425 | Aggregate posting counts only, credited; victim names dropped at capture; no raw data published | **Granted** 2026-10-27 (Julien, 06:16 UTC) on seven conditions, below; publishing switched on the same day (author) | Conditions accepted in the author's reply of 2026-10-28 (12:32 UTC); full thread in the private correspondence record |
| VulnCheck KEV (community) | 2026-10-20 | Email to community@vulncheck.com | **Granted 11 Nov 2026** (VulnCheck's Head of Customer Success Engineering, by email): "our only requirement is attribution of the source data ... you have satisfied our requirements." Follow-up of 9 Nov answered | Derived statistics only (agreement scores, median lags), labeled "VulnCheck KEV"; entries not republished | Awaiting reply. Follow-up sent 9 Nov 2026 (author, 17:08 UTC) to the community and support addresses, asking directly whether derived statistics count as Services Data under Service Terms section 6 | **Granted 11 Nov 2026** (VulnCheck's Head of Customer Success Engineering, by email): "our only requirement is attribution of the source data ... you have satisfied our requirements." Follow-up of 9 Nov answered |
| APNIC Labs | 2026-10-29 | APNIC helpdesk (Labs has no address of its own) | Ticket 00177078 | Per-country DNSSEC-validation and RPKI figures for X20, credited, shown as published | **Granted** 2026-11-01: credit APNIC Labs; figures must accurately represent the source data. Collected from 19 Nov 2026 (two world-map pages a pull) | Reply received by the author 1 Nov, 20:49 ET; details below |
| Shadowserver | 2026-10-20 | Web contact form ("Dashboard Data/Visualization") | Ticket pqaytmyy | Aggregate figures and charts from public dashboard series, credited; no host-level data; asked about export/API for researchers | **Granted 29 Nov 2026** (ticket z25efzfv): "You can use a script to download the set of results needed for the project and not for any commercial use. Please cite Shadowserver as the source." Follow-ups: 10 Nov 2026 through the web contact form (auto-acknowledged as ticket z25efzfv) and 28 Nov 2026 by email to the ticket address, both citing ticket pqaytmyy. **Route, 30 Nov 2026:** reading the public dashboard by script is fine at the study's volume ("It may be easiest if you just scrape for such an amount"); if blocked, read by hand or ask to be allow-listed; the scan API is not offered; a honeypot API key is offered if scripted reading does not work | Conditions: non-commercial use; cite Shadowserver as the source. The study also keeps to what it offered: aggregate, CVE-level and country-level figures only; no host-level data, no IP addresses, nothing resold |

## How a permission request is made (written 12 Nov 2026)

1. **Terms first.** Every site's terms are read and recorded in `docs/TERMS_OF_USE.md`. Most
   sources are under open licences or are public services: the study credits them, keeps to their
   limits and asks nothing.
2. **Ask only when needed:** the terms are silent or unclear about what the study needs
   (publishing derived figures, automated access, a key), or forbid it. Organisations only, never
   individuals.
3. **Use the channel the source names**: its form, its ticket address, its required subject line.
   A message to a general address under another subject can go unrouted.
4. **One plain request:** who is asking, the open registration and repository, exactly which data
   and how often, what is published (aggregates only, credited), what is never kept (IP
   addresses, host data, names), and one clear question. Where a source requires the author's own
   words (Censys), he writes it.
5. **Follow up after two to three weeks, at most twice**, on the same channel, quoting the ticket.
6. **Cutoff: the <!-- date:freeze-session -->22 Dec<!-- /date --> decision session.** A source without a written yes runs under
   Plan 2 from the pilot; a later yes is switched on from the next quarter (decision item 16).
7. **Recorded the same day** here (no contact details), in the private correspondence index, and
   as the switch in `config/sources.yaml`.

Review of 12 Nov 2026: no new requests are needed. Cloudflare Radar's API data is CC BY-NC 4.0
(non-commercial use with credit, which fits the study), and the AI Incident Database's collections
are CC BY-SA 4.0 (the study uses it only as leads, by hand, citing each incident page). Still
open: CrowdSec (its tracker has its own key form and an email fallback with the subject "API key
request"; the 29 Oct email used another subject; resent 13 Nov by email, since the form refuses Gmail addresses), GreyNoise
(followed up 13 Nov through its in-app help chat, the account still on the free plan; members agree to quarterly check-ins and to share
their published work) and Shadowserver (second follow-up sent 28 Nov 2026; it said yes on 29 Nov 2026, see the table above).

## ransomware.live conditions (ticket #3425, 27 Oct 2026)
Authorized for this non-commercial research use on these conditions, which the study meets:
1. **Access** only through the dedicated api-pro endpoint with a personal token (free). The
   collector has no fallback to any other endpoint and records a gap without the token.
2. **Fair usage:** no excessive polling or abusive request volumes. Three requests a pull, 30 minutes
   apart (the study's own rule of no more than one call every 30 minutes; 5 s apart until 11 Nov
   2026); the daily status check no longer reads the ransomware.live site (11 Nov 2026); server
   pushback logged.
3. **Attribution:** ransomware.live named as the source on any page, dashboard, interface,
   report, publication or deliverable using its data (quality report, README, evaluation page,
   status page, Zenodo archive).
4. **No SLA or warranty;** data to be independently verified before critical decisions.
5. **No continuity guarantee:** the service may change or stop without notice (a gap is
   recorded; Plan 2 covers running without it).
6. **No publishing of raw data** in any form (API, file or otherwise): only counts by month,
   group, country and sector are kept; victim records never reach disk.
7. **No cloning** of the ransomware.live website's look, layout or branding.

## Exposure note (27 Oct 2026)
Found in the public/private review of 27 Oct: before ransomware.live had replied, three monthly
aggregate totals from the 22 Oct test run (postings for Jul-Sep 2026, no victim names) were
written into the public run report on the `run-reports` branch, the public run download and the
public data-quality notice. Fixed the same day: the manifest note carries no figures, the
quality report withholds them, and non-publishable sources are moved out of every public output
and kept only in the author's private Drive backup (`snapshot.private`). The figures were also
removed from the current files of the six 22 Oct run reports on `run-reports`; the branch
history was left as it is (author's decision); this note records it. A privacy scan now checks
`main` and `run-reports` every day. Later the same day it emerged that ransomware.live's written
yes had arrived at 06:16 UTC, before the clean-up, so the figures were in fact permitted; the
clean-up stands as the template for sources still awaiting permission.

## Request texts as sent (20 Oct 2026)
Kept so follow-ups can quote them exactly. Copied 26 Oct from the author's sent mail and the
ransomware.live ticket page; contact details removed.

**VulnCheck** (email to community@vulncheck.com, 20 Oct 2026 18:12 UTC; subject "Derived
statistics from VulnCheck KEV in a non-commercial research project"; no reply as of 26 Oct):

> Hello,
>
> I'm setting up a free, non-commercial, pre-registered research project that tracks how
> quickly vulnerabilities are exploited compared with how quickly they are patched:
> https://github.com/pagagne/internet-security-snapshot.
>
> I plan to use VulnCheck KEV through a community account. I'd publish only derived
> statistics: agreement scores between VulnCheck KEV, CISA KEV, and Shadowserver, and median
> reporting lags. I'd label every chart and table "VulnCheck KEV," as your attribution notice
> requires. I would not republish the entries themselves.
>
> Could you confirm that publishing these derived statistics is fine under the community
> terms? If you need anything else from me, please let me know.
>
> Thank you,
>
> Paul A. Gagne

**ransomware.live** (support ticket #3425, category Other, 20 Oct 2026 18:29; title
"Permission for non-commercial research use of aggregate counts"; still open with no reply as
of 26 Oct, although the confirmation promised one within 2 business days):

> Hello,
>
> I run a free, non-commercial research project that tracks visible ransomware harm each
> quarter: https://github.com/pagagne/internet-security-snapshot. The research plan is
> pre-registered on OSF.
>
> I've registered for a free PRO API key and would like to use it to collect posting counts
> by date, group, sector and country, once per quarter. I would publish only aggregate counts,
> credited to ransomware.live, and drop victim names when collecting so they are never stored
> or published.
>
> Could you confirm this use is acceptable under your terms for a non-commercial research
> project?
>
> Thank you,

**Shadowserver** (web contact form, topic "Dashboard Data/Visualization", ticket pqaytmyy):
text not kept; no copy in the author's mail. What was asked is in the table above.

**Points for the Shadowserver follow-up** (moved to 10 Nov 2026) (reply to contact@shadowserver.org with
"[Ticket #pqaytmyy]" in the subject; Claude drafts, the author sends):
- Recap: free, non-commercial, pre-registered study (OSF DOI 10.17605/OSF.IO/3XT82); aggregate
  country- and CVE-level figures only, credited; no host-level data, nothing resold.
- The specific ask: may the study download the public dashboard series for a short list of
  named CVEs (about 12-100 a quarter) once a quarter, by a script or an API key, and publish
  derived figures (exposure half-life, share still exposed) with credit?
- The fallback, stated openly: if automated access isn't possible, the study would read those
  few series by hand from the public dashboard each quarter and cite them; does that fit the
  dashboard's terms?
- Attribution: ask for their preferred credit wording.
- Timing: decisions are fixed on <!-- date:freeze-session -->22 Dec 2026<!-- /date -->; a later yes is switched on the next quarter.

## Requests planned (25 Oct 2026 brainstorm)

| Source | When | Channel | What will be asked | Status |
|---|---|---|---|---|
| Censys research access | 28 Oct 2026 | Email to research-access-request@censys.com (written by the author, no AI tools, as Censys requires), sent 20:29 UTC | Research access for the exposure reference (annual check) and exposure counts; aggregates only, no host-level data, no scanning | Sent; follow-up 21:07 UTC added the access type (extra API credits; BigQuery on the author's Google account) and agreement to the Terms of Service. Reply expected within a few days (reminder 4 Nov). Censys username is his Gmail address, already in both emails. Not stated: recency, explicit non-commercial and citation. **Declined 10 Nov 2026** (ticket RS-536): "doesn't fall under our requirements for research access", no further reason, with a pointer to their research-access article. No effect on the pilot or the quarterly results: Censys was only for the annual check's exposure reference (first check published March 2028; scan data needed by 31 Jan 2028). Next step decided by the author on 10 Nov: no action now; at the 15 March 2027 annual review he decides whether to reapply (in his own words, to the research address in their article, stating recency, non-commercial use and citation), plan a paid licence, or drop the scan-data reference. **18 Nov 2026: the author decided to revisit sooner** with a narrower request (aggregate counts for named products, delayed data, non-commercial use and citation stated); Claude's research brief is private; the author writes the email. |
| Censys research access, revised request | 29 Nov 2026 | Email to Censys's research address given in the help article their decline linked (the October emails used another address), written by the author in his own words, referring to ticket RS-536 | A narrower ask: once a quarter, aggregate counts of internet-facing services on vulnerable versus fixed versions for that quarter's new CISA KEV flaws and a short list of AI infrastructure products; never host lists; delayed data fine; or Censys's own team shares the totals, credited | Sent 29 Nov 2026, 14:48 ET. States the two items missing in October (recency; non-commercial use and citing Censys) and agreement to the Terms of Service as a Researcher Customer; aggregates only, no scanning or host-level data. Awaiting reply; a yes before the 22 Dec session could still be considered for the pilot, a later one goes to the 15 Mar 2027 review **17 Dec 2026:** no reply; the author plans a follow-up email after his trip (reminder 22 Dec) **19 Dec 2026:** the address used opened no ticket (October's had opened RS-536 at once), so this request may not have arrived; resent as a reply on RS-536 the same day (next row) |
| Censys research access, request on ticket RS-536 | 19 Dec 2026 | Reply on the RS-536 ticket thread, to the research-access request address that opened it, written by the author in his own words | The same narrow ask (quarterly aggregate counts, affected versus fixed versions, for each quarter's new CISA KEV flaws and a short AI infrastructure list; never host lists; week-old data fine; or Censys-provided totals, credited), plus a question whether research access covers current platform data or only historical data | Sent 19 Dec 2026, 20:31 ET. Notes that the 29 Nov request may not have arrived; confirms non-commercial use, citing Censys, the Terms of Service as a Researcher Customer and his username; aggregates only, no scanning or host-level data. Awaiting reply; a yes by 29 Dec could still be used for the pilot, a later one from the first scored quarter or the 15 Mar 2027 review |
| GreyNoise research (VIP) access | 29 Oct 2026 | GreyNoise Research Community Access form | Research access for an open, published study: tags and first-seen activity for 80-100 CVEs a quarter; aggregates only, credited; no IP or host data | **Granted 17 Nov 2026** (email from a GreyNoise product manager, after a call that day): Researcher access active; free to use GreyNoise data for non-commercial purposes; credit asked: "Data provided by GreyNoise". 90 days of history, unlimited lookups, CVE details. A private six-month rolling copy of daily tag counts asked the same day: **agreed 18 Nov 2026** in writing ("Confirmed, good to go here!"); the weekly sweep of tagged CVEs agreed the same day ("a weekly pull is fine too"). GreyNoise also says tags go back 90 days; confirmed through the API the same day (days=90). On 23 Dec 2026 GreyNoise explained its CVE timeline date field: when public evidence of exploitation became available, as recorded by third-party sources (not GreyNoise's own first sighting); no per-CVE first-observed date is offered under research access. Reading the 90-day activity of GreyNoise's tags on AI products and the shared planes AI stacks use (X5 and X11), counts only, quarterly: **agreed 19 Nov 2026** ("That sounds fine, no problem at all!", same usage and attribution). Study use: per-CVE totals and dates only, never IPs; with 90 days, the age of attacked flaws (author, 16 Nov) |
| CrowdSec CVE tracker | 29 Oct 2026 | Email / API key request form | An API key, and whether publishing aggregate figures (phase, dates, counts per CVE), credited, is allowed; no IP addresses stored or published | Sent 29 Oct (author), no reply; followed up 13 Nov by email under the required subject "API key request" (the key form refuses Gmail addresses) **19 Dec 2026:** third request sent (contact and support addresses), asking for CrowdSec's researcher read-only access; answer wanted by 29 Dec, else asked again in March 2027 |

## Free sources used without a request (terms read 25 Oct 2026)

| Source | Terms that matter | How the project complies |
|---|---|---|
| SANS Internet Storm Center web-honeypot files | Attribution required ("SANS Technology Institute, Internet Storm Center, https://isc.sans.edu"); no reselling; the site carries a non-commercial licence; at most one download an hour | Two files once a month, an hour apart (from 11 Nov 2026); aggregates only (no URLs, no IP addresses); credited on every output |
| ENISA EU Vulnerability Database | Public EU service | Dropped 25 Oct: its exploited list mirrors KEV |
| Google Project Zero "0day In the Wild" sheet | Public community resource | Zero-day check (X15); cited |
| deps.dev | Generated data under CC-BY 4.0 | Aggregates; credited |
| OSV and GitHub advisories | Public; OSV data CC-BY 4.0 | Version lists only; credited |
| WordPress.org plugin statistics | Public API | Version shares only |
| inthewild.io | Apache 2.0 | Dropped 25 Oct: no exploitation reports after Dec 2024; re-checked 22 Dec for the wide-net T1(a) test (build-out item 64) |
| Microsoft Security Update Guide (CVRF API) | Public, no key or sign-in since 2021; Microsoft's website terms | Release dates and the "Exploited" flag per CVE, for the wide-net T1(a) line (build-out item 64, 22 Dec 2026); facts only, credited |

## Terms read for the global sources (28 Oct 2026)
- **CERT-FR (ANSSI):** site content under the Licence ouverte / open licence (Etalab), unless
  stated otherwise; commercial exploitation needs ANSSI's prior leave; no framing of pages; no
  logos (cyber.gouv.fr legal notice). The study uses alert titles, CVE IDs and dates, credited.
- **RIPEstat (29 Oct):** research use allowed with notice to the RIPE NCC and credit to the RIPE
  NCC, but art. 3.3 forbids re-packaging, compiling or re-distributing its data: **not used.**
- **UK ICO (29 Oct):** text content under the Open Government Licence v3.0 unless stated
  otherwise; the incident-trends CSV is used for counts, credited to the ICO.
- **OAIC (29 Oct):** site content under CC BY 4.0, credit "Office of the Australian Information
  Commissioner website - www.oaic.gov.au"; logos, coat of arms and images excluded.
- **APNIC Labs (29 Oct):** no terms published for Labs measurement data (none on
  stats.labs.apnic.net or labs.apnic.net either); written leave requested by the author 29 Oct
  18:35 UTC through APNIC's helpdesk (Labs has no address of its own). **Granted 1 Nov 2026**
  (ticket 00177078, reply received by the author 1 Nov, 20:49 ET): the study may use the APNIC
  Labs figures as described, provided APNIC Labs is appropriately credited and the figures are an
  accurate representation of the source data. X20 can go ahead (collector to build).
- **JPCERT/CC (29 Oct, found by the terms_scout probe):** "ご利用にあたってのお願い"
  (https://www.jpcert.or.jp/guide.html, updated 2026-10-05). Quoting its published documents is
  free, naming the source, document and URL; JPCERT/CC asks, as a courtesy, to be told by email
  to its PR office where, when and how it is quoted; reprinting or redistributing whole
  documents needs contacting them first; logos and trademarks need permission. The study uses
  only alert titles, CVE IDs and dates, credited: **allowed**. Courtesy notice sent by the
  author 29 Oct 18:21 UTC (covers quoting and linking; no reply needed). PR office address confirmed by the author from the English terms page
  (kept in the private correspondence index, not here). Two further conditions on the same page:
  linking is free, with the same courtesy email; and any email or communication that links to
  their site must tell readers they are being linked to JPCERT/CC's site. Their page addresses
  may change without notice (see the 29 Oct inquiry on source stability). **Confirmed in writing
  3 Nov 2026** (reply from JPCERT/CC's Public Relations team): the study may use documents
  published on their website, as proposed, provided the source is properly credited.
- **ENISA:** not used for now (no regular counts found; March review).
- **PDPC (Singapore):** its site answered the workflow with a bot check (HTTP 202, empty page);
  not to be worked around.

## Terms already accepted

- **ransomware.live Fair Usage Policy** (accepted 2026-10-20 when generating the PRO API
  key): no excessive polling; no relaying third-party queries; no re-serving data as an
  API or feed; one account and key; **no publishing of raw data in any form**; no
  website that mimics ransomware.live. The collector therefore keeps only aggregate
  counts in any saved or published output, including GitHub Actions artifacts.
- **VulnCheck Service Terms** (revised 6 July 2026; accepted 2026-10-20 on community
  sign-up). Relevant points: free offerings require a prominent attribution notice on
  any output that uses the data; free-tier data may not be used to train or fine-tune AI
  models; VulnCheck may name the user as a customer in marketing; and Section 6 says
  "Customer may not make the Services Data available for free or under an open source
  or similar license" and bars derivative works. Whether derived statistics (agreement
  scores, median lags) count as Services Data is unclear, so **nothing derived from
  VulnCheck is published until VulnCheck confirms in writing**. **Confirmed 11 Nov 2026:** VulnCheck
  replied that for community data its only requirement is attribution of the source data and
  that the study's plan (derived statistics labelled "VulnCheck KEV", no entries republished)
  satisfies its requirements. **Switched on by the author, 11 Nov 2026,** from the <!-- date:dry-run -->1 Dec<!-- /date --> dry run
  (config/sources.yaml: collect and publish on, raw_public off): the collector
  (`snapshot.collect.vulncheck`) takes VulnCheck's offline backup once a pull, keeps a per-CVE table
  in the bundle's private part only, and feeds T_exploit (T1, T3); the VulnCheck-CISA part of I6 is
  computed for the record, but I6 stays "not available" until Shadowserver (decision of 29 Oct).
  Every chart or table using it says "VulnCheck KEV". Since the 11 Nov permission, published
  T1/T3 dates use the earliest of CISA KEV and VulnCheck KEV (derived statistics only, credited);
  the per-CVE table is never republished. XDB stays private. The I6 agreement check waits for
  Shadowserver. (Sentence corrected 4 Dec 2026: it still described the position before permission.)

## Keys saved as GitHub repository secrets

`RANSOMWARE_LIVE_KEY`, `NVD_API_KEY`, `VULNCHECK_TOKEN`, `CLOUDFLARE_TOKEN` (all added
2026-10-20). `SEC_USER_AGENT` (the SEC requires a User-Agent with the requester's name and
contact email, e.g. "Name name@example.com"; it is sent only to sec.gov). The Cloudflare token is limited to Account → Radar → Read, with no IP filter
and no expiry.
