# Data quality: 2026Q4 (dry-run)

## 1. Sources

| Source | Status | Note |
|---|---|---|
| cisa_kev | ok |  |
| cisa_kev | ok | 1826 entries |
| cve_org | ok | 446916 records; raw JSON pinned by commit, not copied |
| nvd | ok | 46138 CVEs published 2026-10-01..2026-12-14; key=yes |
| epss | ok | 75 days 2026-10-01..2026-12-14, step 1d; CVE IDs from 2025 on; 0 day(s) missing |
| sec_edgar | ok | 3 filings |
| sec_edgar | ok | 7944 registrants |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| ransomware_live | ok | aggregate counts only, no victim names; 520 rows |
| vulncheck_kev | ok | kept privately; derived statistics only are published, credited VulnCheck KEV |
| apnic_labs | ok | 239 countries; 90-day average 2026-09-15..2026-12-13 (quarter not over: latest data); Source: APNIC Labs (stats.labs.apnic.net), used with p |
| apnic_labs | ok | 231 countries; 112-day sliding 2026-08-25..2026-12-14 (quarter not over: latest data); Source: APNIC Labs (stats.labs.apnic.net), used with  |

Server pushback: none (no 429 or 403 replies from any source).

## 2. CVE records published in the quarter

- Published: **45,724**; rejected in the same window: 97
- With a CVSS score in the CVE record: 91.8%
- With a CWE (weakness) ID: 90.5%; root cause 'other_unknown': 38.7%
- With vendor/product names: 98.7%
- With CISA Vulnrichment (ADP): 88.4%
- CISA exploitation status: none 34,438, poc 5,889, none recorded 5,327, active 70
- Days from publication to CISA scoring: median 0.7, 90th percentile 5.9

## 2b. Published-count cross-check (I5)

CVE records published in this quarter and the same quarter of earlier years: our count from the CVE List against NVD's own count for the same dates (rejected records excluded). A difference over 5% is flagged; dates can differ by a day between the two.

| Year | Our count | NVD count | Difference |
|---|---|---|---|
| 2023 | 7,806 | 7,779 | +0.3% |
| 2024 | 11,053 | 11,051 | +0.0% |
| 2025 | 12,786 | 12,784 | +0.0% |
| 2026 | 45,724 | 45,733 | -0.0% |

- Counts agree within tolerance.

## 3. NVD compared with CVE.org

- NVD CVEs published in the window: 46,138; in both: 45,302; CVE.org only: 422; NVD only: 836
- NVD status: Deferred 17,998, Awaiting Analysis 10,784, Analyzed 8,947, Received 5,958, Modified 878, Rejected 835, Undergoing Analysis 738
- Share analyzed by NVD, by publication month: 2026-10 27%, 2026-11 19%, 2026-12 8%
- CVE record has no CVSS but NVD does: 6 (NVD could fill these)
- Both scored: 41,261; differ by 1.0 or more: 6.3%; cross the 8.0 line differently: 396
- No product names in CVE record but NVD has CPE products: 13

## 4. CISA KEV dates across sources

- KEV entries: 1,826
- In KEV and NVD with a KEV date: 70; same date: 100.0%
- Quarter CVEs in KEV: 70; marked 'active' by CISA Vulnrichment: 70; in both: 70

## 5. Cohort pools (eligible CVEs per month)

Slot c still needs the internet-facing hand check, slot d the AI-credit check.

| Month | a edge | b web/collab | c other | d AI candidates |
|---|---|---|---|---|
| 2026-10 | 54 | 73 | 3,745 | 62 |
| 2026-11 | 83 | 89 | 4,036 | 113 |
| 2026-12 | 59 | 63 | 2,715 | 37 |

- Eligible CVEs without product names (fall to slot c by default): 118 of 10,917

## 6. AI-credit review load

- Candidates: 645 (1.4% of CVEs); distinct credit texts to review: 245
- Matched only on a lab name (stricter review): 158
- AI-looking credits matching no term (watchlist scan): 206

## 7. EPSS

- Days captured: 75; rows: 9,728,336; file size: 68.8 MB
- Quarter CVEs with a score on the last day: 97.3%

## 8. Ransomware leak-site counts (aggregates)

_Source: ransomware.live (https://www.ransomware.live), used with permission; aggregate counts only._

- 2026-10: 1,085 postings, 83 groups; unknown country 13.7%, unknown sector 10.7%
- 2026-11: 1,239 postings, 80 groups; unknown country 13.2%, unknown sector 11.3%
- 2026-12: 920 postings, 78 groups; unknown country 9.0%, unknown sector 13.0%

## 9. SEC 8-K Item 1.05

- 3 filings (3 original 8-Ks) against 7,944 registrants: 0.378 per 1,000
- Search "Item 1.05" [8-K]: 7 hits, 7 read, forms {'8-K': 7}, with Item 1.05: 3
- Search "Item 1.05" [8-K/A]: 0 hits, 0 read, forms {}, with Item 1.05: 0
- Search "Material Cybersecurity Incidents" [8-K]: 6 hits, 6 read, forms {'8-K': 6}, with Item 1.05: 3
- Search "Material Cybersecurity Incidents" [8-K/A]: 0 hits, 0 read, forms {}, with Item 1.05: 0

## 10. Cloudflare Radar

- ai_bots_by_user_agent_timeseries: ok
- attacks_layer3_timeseries: ok
- attacks_layer7_by_vertical: ok
- attacks_layer7_timeseries: ok
- http_bot_class_timeseries: ok

## 11. Drift checks

Compared with the previous run (2026Q4 dry-run).

- No drift flagged.

## 12. Row counts against history (W1)

Compared with 1 earlier quarter(s): 2026Q3; window-based sources prorated to 82% of the quarter.

| Rows | This run | History average | Expected | Status |
|---|---|---|---|---|
| apnic/apnic_dnssec_by_country.parquet | 239 | none | - | no history |
| apnic/apnic_rpki_by_country.parquet | 231 | none | - | no history |
| cve/cve_records.parquet | 446,916 | 417,647 | 417,647 | ok |
| epss/epss_scores.parquet | 9,728,336 | 11,759,037 | 9,583,615 | ok |
| kev/kev_entries.parquet | 1,826 | 1,766 | 1,766 | ok |
| nvd/nvd_cves.parquet | 46,138 | 37,369 | 30,456 | ok |
| radar/series_ok | 5 | 5 | 5 | ok |
| ransomware/ransomware_counts.parquet | 520 | 539 | 439 | ok |
| sec/sec_8k_item105.parquet | 3 | 11 | 9 | ok |
| vulncheck/vulncheck_kev.parquet | 6,381 | none | - | no history |

- No source below half its history.
