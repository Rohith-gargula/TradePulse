# Export data dictionary

## exposure_metrics.csv (slice-level)

| Column | Type / units | Meaning |
|---|---|---|
| reporter_code, iso3, reporter_name | integer, text, text | UN Comtrade reporter identifier and display name |
| hs_code, product_name | text | HS heading and descriptive category |
| year | integer | Calendar year |
| world_import_usd | USD | Reported world import value from the source |
| partner_count | integer | Number of positive-value non-world partner categories |
| coverage_ratio | ratio | Sum of non-world partner values / reported world total |
| quality_status | text | PASS, MISSING_SOURCE, NO_RECORDS, MISSING_WORLD, ZERO_WORLD, NO_PARTNERS or RECONCILIATION_FAIL |
| hhi | 0–1 | Sum squared normalized partner shares |
| top1_share, top3_share | 0–1 | Largest / three largest categories as proportion of normalized partner value |
| top_partner | text | Largest reported source category; not a firm or necessarily a country |
| yoy_change | ratio | Change in nominal world import value from prior consecutive passing year |
| inflation_pct, gdp_growth_pct | percentage points | WDI reporter CPI inflation and real GDP growth |
| concentration_component | 0–1 | Capped HHI/0.25 |
| dependency_component | 0–1 | Top-one share |
| decline_component | 0–1 | Capped negative YoY / 0.30; null when prior comparison unavailable |
| exposure_score | 0–100 | Weighted heuristic using the three components |
| stress_loss_usd | USD | 30% × largest recorded partner-category value |
| stress_loss_share | ratio | Stress loss / world imports |
| source_rows | integer | Number of source trade rows, including world row |

Nulls are written as empty CSV cells; never interpret an empty score as zero.

## Other exports

- top_partner_shares.csv: reporter ISO3, HS, year, ranked partner-category label, positive normalized share. At most five rows per passing slice. Not raw bilateral values.
- quality_audit.csv: expected slice key, source record count, quality status and coverage ratio.
- source_manifest.csv: raw-response filename, record count, provider, query URL, UTC retrieval time, response SHA-256, retrieval status. Actual raw data is not distributed in this repository.
- score_sensitivity.csv: latest scored slice key, alternative weight scores, dense ranks and rank range (max minus minimum).
- build_summary.json: snapshot-level counts, leading scored rows and sensitivity summary.
