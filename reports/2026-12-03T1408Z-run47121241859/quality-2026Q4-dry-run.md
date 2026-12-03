# Data quality: 2026Q4 (dry-run)

## 1. Sources

| Source | Status | Note |
|---|---|---|
| cisa_kev | ok |  |
| cisa_kev | ok | 1810 entries |
| vulncheck_kev | ok | kept privately; derived statistics only are published, credited VulnCheck KEV |
| apnic | gap | ValueError: APNIC rpki: window dates not found on the page |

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
| kev/kev_entries.parquet | 1,810 | 1,766 | 1,766 | ok |
| vulncheck/vulncheck_kev.parquet | 6,227 | none | - | no history |

- No source below half its history.
