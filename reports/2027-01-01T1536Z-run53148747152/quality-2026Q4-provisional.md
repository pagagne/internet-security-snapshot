# Data quality: 2026Q4 (provisional)

## 1. Sources

| Source | File | Status | Note |
|---|---|---|---|
| cisa_kev | kev/known_exploited_vulnerabilities.json | ok |  |
| cisa_kev | kev/kev_entries.parquet | ok | 1883 entries |
| cve_org | cve/cve_records.parquet | ok | 457276 records; raw JSON pinned by commit, not copied |
| nvd | nvd/nvd_cves.parquet | ok | 56562 CVEs published 2026-10-01..2026-12-31; key=yes |
| epss | epss/epss_scores.parquet | ok | 92 days 2026-10-01..2026-12-31, step 1d; CVE IDs from 2025 on; 0 day(s) missing |
| sec_edgar | sec/sec_8k_item105.parquet | ok | 4 filings |
| sec_edgar | sec/sec_8k_cyber.parquet | ok | 24 counted cyber-incident 8-Ks of 648 matched |
| sec_edgar | sec/sec_summary.json | ok | 7769 registrants |
| cloudflare_radar | radar/attacks_layer7_timeseries.json | ok |  |
| cloudflare_radar | radar/attacks_layer3_timeseries.json | ok |  |
| cloudflare_radar | radar/attacks_layer7_by_vertical.json | ok |  |
| cloudflare_radar | radar/http_bot_class_timeseries.json | ok |  |
| cloudflare_radar | radar/ai_bots_by_user_agent_timeseries.json | ok |  |
| ransomware_live | ransomware/ransomware_counts.parquet | ok | aggregate counts only, no victim names; 579 rows |
| vulncheck_kev | vulncheck/vulncheck_kev.parquet | ok | kept privately; derived statistics only are published, credited VulnCheck KEV |
| apnic_labs | apnic/apnic_dnssec_by_country.parquet | ok | 239 countries; 90-day average 2026-10-02..2026-12-30 (quarter not over: latest data); Source: APNIC Labs (stats.labs.apnic.net), used with p |
| apnic_labs | apnic/apnic_rpki_by_country.parquet | ok | 231 countries; 112-day sliding 2026-09-11..2026-12-31 (quarter not over: latest data); Source: APNIC Labs (stats.labs.apnic.net), used with  |

Server pushback: none (no 429 or 403 replies from any source).

## 2. CVE records published in the quarter

- Published: **55,764**; rejected in the same window: 111
- With a CVSS score in the CVE record: 92.2%
- With a CWE (weakness) ID: 90.7%; root cause 'other_unknown': 20.2%
- With vendor/product names: 98.4%
- With CISA Vulnrichment (ADP): 89.3%
- CISA exploitation status: none 42,115, poc 7,561, none recorded 5,981, active 107
- Days from publication to CISA scoring: median 0.7, 90th percentile 5.6

## 2b. Published-count cross-check (I5)

CVE records published in this quarter and the same quarter of earlier years: our count from the CVE List against NVD's own count for the same dates (rejected records excluded). A difference over 5% is flagged; dates can differ by a day between the two.

| Year | Our count | NVD count | Difference |
|---|---|---|---|
| 2023 | 7,806 | 7,779 | +0.3% |
| 2024 | 11,053 | 11,051 | +0.0% |
| 2025 | 12,785 | 12,783 | +0.0% |
| 2026 | 55,764 | 55,750 | +0.0% |

- Counts agree within tolerance.

## 3. NVD compared with CVE.org

- NVD CVEs published in the window: 56,562; in both: 55,560; CVE.org only: 204; NVD only: 1,002
- NVD status: Deferred 22,830, Awaiting Analysis 13,504, Analyzed 10,801, Received 7,103, Rejected 997, Modified 909, Undergoing Analysis 418
- Share analyzed by NVD, by publication month: 2026-10 27%, 2026-11 20%, 2026-12 12%
- CVE record has no CVSS but NVD does: 3 (NVD could fill these)
- Both scored: 50,848; differ by 1.0 or more: 6.7%; cross the 8.0 line differently: 513
- No product names in CVE record but NVD has CPE products: 26

## 4. CISA KEV dates across sources

- KEV entries: 1,883
- In KEV and NVD with a KEV date: 107; same date: 100.0%
- Quarter CVEs in KEV: 107; marked 'active' by CISA Vulnrichment: 107; in both: 107

## 5. Cohort pools (eligible CVEs per month)

Slot c still needs the internet-facing hand check, slot d the AI-credit check.

| Month | a edge | b web/collab | c other | d AI candidates |
|---|---|---|---|---|
| 2026-10 | 11 | 74 | 3,787 | 70 |
| 2026-11 | 49 | 89 | 4,070 | 116 |
| 2026-12 | 35 | 85 | 4,830 | 105 |

- Eligible CVEs without product names (fall to slot c by default): 171 of 13,030

## 6. AI-credit review load

- Candidates: 987 (1.8% of CVEs); distinct credit texts to review: 328
- Matched only on a lab name (stricter review): 373
- AI-looking credits matching no term (watchlist scan): 249

## 7. EPSS

- Days captured: 92; rows: 12,444,182; file size: 88.0 MB
- Quarter CVEs with a score on the last day: 98.9%

## 8. Ransomware leak-site counts (aggregates)

_Source: ransomware.live (https://www.ransomware.live), used with permission; aggregate counts only._

- 2026-10: 1,083 postings, 83 groups; unknown country 13.6%, unknown sector 10.6%
- 2026-11: 1,226 postings, 80 groups; unknown country 13.1%, unknown sector 10.5%
- 2026-12: 1,826 postings, 113 groups; unknown country 9.4%, unknown sector 8.1%

## 9. SEC 8-K Item 1.05

- 4 filings (4 original 8-Ks) against 7,769 registrants: 0.515 per 1,000
- Search "Item 1.05" [8-K]: 9 hits, 9 read, forms {'8-K': 9}, with Item 1.05: 4
- Search "Item 1.05" [8-K/A]: 0 hits, 0 read, forms {}, with Item 1.05: 0
- Search "Material Cybersecurity Incidents" [8-K]: 8 hits, 8 read, forms {'8-K': 8}, with Item 1.05: 4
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

Compared with 1 earlier quarter(s): 2026Q3.

| Rows | This run | History average | Expected | Status |
|---|---|---|---|---|
| apnic/apnic_dnssec_by_country.parquet | 239 | none | - | no history |
| apnic/apnic_rpki_by_country.parquet | 231 | none | - | no history |
| cve/cve_records.parquet | 457,276 | 417,647 | 417,647 | ok |
| epss/epss_scores.parquet | 12,444,182 | 11,759,037 | 11,759,037 | ok |
| kev/kev_entries.parquet | 1,883 | 1,766 | 1,766 | ok |
| nvd/nvd_cves.parquet | 56,562 | 37,369 | 37,369 | ok |
| radar/series_ok | 5 | 5 | 5 | ok |
| ransomware/ransomware_counts.parquet | 579 | 539 | 539 | ok |
| sec/sec_8k_item105.parquet | 4 | 11 | 11 | ok |
| vulncheck/vulncheck_kev.parquet | 6,664 | none | - | no history |

- No source below half its history.
