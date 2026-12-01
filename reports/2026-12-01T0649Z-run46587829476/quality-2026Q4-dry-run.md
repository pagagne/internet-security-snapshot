# Data quality: 2026Q4 (dry-run)

## 1. Sources

| Source | Status | Note |
|---|---|---|
| cisa_kev | ok |  |
| cisa_kev | ok | 1808 entries |
| cve_org | ok | 435430 records; raw JSON pinned by commit, not copied |
| nvd | ok | 34853 CVEs published 2026-10-01..2026-11-30; key=yes |
| epss | ok | 61 days 2026-10-01..2026-11-30, step 1d; CVE IDs from 2025 on; 0 day(s) missing |
| sec_edgar | ok | 1 filings |
| sec_edgar | ok | 7965 registrants |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| cloudflare_radar | ok |  |
| ransomware_live | ok | aggregate counts only, no victim names; 363 rows |
| vulncheck_kev | ok | kept privately; derived statistics only are published, credited VulnCheck KEV |
| apnic | gap | ValueError: APNIC dnssec: window dates not found on the page |

Server pushback: none (no 429 or 403 replies from any source).

## 2. CVE records published in the quarter

- Published: **34,360**; rejected in the same window: 80
- With a CVSS score in the CVE record: 92.5%
- With a CWE (weakness) ID: 91.1%; root cause 'other_unknown': 38.3%
- With vendor/product names: 98.5%
- With CISA Vulnrichment (ADP): 87.6%
- CISA exploitation status: none 25,375, poc 4,655, none recorded 4,275, active 55
- Days from publication to CISA scoring: median 0.8, 90th percentile 6.1

## 2b. Published-count cross-check (I5)

CVE records published in this quarter and the same quarter of earlier years: our count from the CVE List against NVD's own count for the same dates (rejected records excluded). A difference over 5% is flagged; dates can differ by a day between the two.

| Year | Our count | NVD count | Difference |
|---|---|---|---|
| 2023 | 7,806 | 7,779 | +0.3% |
| 2024 | 11,053 | 11,051 | +0.0% |
| 2025 | 12,786 | 12,784 | +0.0% |
| 2026 | 34,360 | 34,361 | -0.0% |

- Counts agree within tolerance.

## 3. NVD compared with CVE.org

- NVD CVEs published in the window: 34,853; in both: 34,134; CVE.org only: 226; NVD only: 719
- NVD status: Deferred 13,225, Awaiting Analysis 8,088, Analyzed 6,703, Received 5,052, Modified 773, Rejected 718, Undergoing Analysis 294
- Share analyzed by NVD, by publication month: 2026-10 25%, 2026-11 14%
- CVE record has no CVSS but NVD does: 0 (NVD could fill these)
- Both scored: 31,128; differ by 1.0 or more: 6.2%; cross the 8.0 line differently: 293
- No product names in CVE record but NVD has CPE products: 12

## 4. CISA KEV dates across sources

- KEV entries: 1,808
- In KEV and NVD with a KEV date: 54; same date: 100.0%
- Quarter CVEs in KEV: 54; marked 'active' by CISA Vulnrichment: 55; in both: 54

## 5. Cohort pools (eligible CVEs per month)

Slot c still needs the internet-facing hand check, slot d the AI-credit check.

| Month | a edge | b web/collab | c other | d AI candidates |
|---|---|---|---|---|
| 2026-10 | 54 | 73 | 3,748 | 62 |
| 2026-11 | 83 | 88 | 4,014 | 112 |
| 2026-12 | 0 | 0 | 10 | 0 |

- Eligible CVEs without product names (fall to slot c by default): 109 of 8,070

## 5b. X5 (exploratory): flaws in AI software

- Eligible CVEs affecting AI software: 76 of 8,070 (0.9%)
- Quarter CVEs in KEV affecting AI software: 0 of 54

## 6. AI-credit review load

- Candidates: 512 (1.5% of CVEs); distinct credit texts to review: 192
- Matched only on a lab name (stricter review): 133
- AI-looking credits matching no term (watchlist scan): 200

## 7. EPSS

- Days captured: 61; rows: 7,645,947; file size: 53.7 MB
- Quarter CVEs with a score on the last day: 94.9%

## 8. Ransomware leak-site counts (aggregates)

_Source: ransomware.live (https://www.ransomware.live), used with permission; aggregate counts only._

- 2026-10: 1,093 postings, 83 groups; unknown country 14.4%, unknown sector 11.1%
- 2026-11: 1,287 postings, 80 groups; unknown country 13.1%, unknown sector 14.6%

## 9. SEC 8-K Item 1.05

- 1 filings (1 original 8-Ks) against 7,965 registrants: 0.126 per 1,000
- Search "Item 1.05" [8-K]: 5 hits, 5 read, forms {'8-K': 5}, with Item 1.05: 1
- Search "Item 1.05" [8-K/A]: 0 hits, 0 read, forms {}, with Item 1.05: 0
- Search "Material Cybersecurity Incidents" [8-K]: 4 hits, 4 read, forms {'8-K': 4}, with Item 1.05: 1
- Search "Material Cybersecurity Incidents" [8-K/A]: 0 hits, 0 read, forms {}, with Item 1.05: 0

## 10. Cloudflare Radar

- ai_bots_by_user_agent_timeseries: ok
- attacks_layer3_timeseries: ok
- attacks_layer7_by_vertical: ok
- attacks_layer7_timeseries: ok
- http_bot_class_timeseries: ok

## 11. Drift checks

Compared with the previous run (None None).

- **apnic: gap this run, ok in the previous run**

## 12. Row counts against history (W1)

Compared with 1 earlier quarter(s): 2026Q3; window-based sources prorated to 66% of the quarter.

| Rows | This run | History average | Expected | Status |
|---|---|---|---|---|
| cve/cve_records.parquet | 435,430 | 417,647 | 417,647 | ok |
| epss/epss_scores.parquet | 7,645,947 | 11,759,037 | 7,796,242 | ok |
| kev/kev_entries.parquet | 1,808 | 1,766 | 1,766 | ok |
| nvd/nvd_cves.parquet | 34,853 | 37,369 | 24,776 | ok |
| radar/series_ok | 5 | 5 | 5 | ok |
| ransomware/ransomware_counts.parquet | 363 | 539 | 357 | ok |
| sec/sec_8k_item105.parquet | 1 | 11 | 7 | ok |
| vulncheck/vulncheck_kev.parquet | 6,193 | none | - | no history |

- No source below half its history.
