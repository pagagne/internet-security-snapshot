# Data quality: 2026Q4 (dry-run)

## 1. Sources

| Source | Status | Note |
|---|---|---|
| cisa_kev | ok |  |
| cisa_kev | ok | 1810 entries |
| vulncheck_kev | ok | kept privately; derived statistics only are published, credited VulnCheck KEV |
| apnic_labs | ok | 240 countries; 90-day average 2026-09-03..2026-12-01 (quarter not over: latest data); Source: APNIC Labs (stats.labs.apnic.net), used with p |
| apnic_labs | ok | 161 countries; 112-day sliding 2026-08-13..2026-12-02 (quarter not over: latest data); Source: APNIC Labs (stats.labs.apnic.net), used with  |

Server pushback: none (no 429 or 403 replies from any source).

## 4. CISA KEV dates across sources

- KEV entries: 1,810

## 11. Drift checks

Compared with the previous run (2026Q4 dry-run).

- No drift flagged.

## 12. Row counts against history (W1)

Compared with 1 earlier quarter(s): 2026Q3; window-based sources prorated to 68% of the quarter.

| Rows | This run | History average | Expected | Status |
|---|---|---|---|---|
| apnic/apnic_dnssec_by_country.parquet | 240 | none | - | no history |
| apnic/apnic_rpki_by_country.parquet | 161 | none | - | no history |
| kev/kev_entries.parquet | 1,810 | 1,766 | 1,766 | ok |
| vulncheck/vulncheck_kev.parquet | 6,227 | none | - | no history |

- No source below half its history.
