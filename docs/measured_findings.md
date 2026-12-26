# TradePulse — measured findings (historical snapshot)

## Scope and evidence

The pipeline processed **4,049 UN Comtrade trade records**, across 4 reporting economies, 3 HS headings and 5 years (2020–2024). It also loaded 20 reporter/year macro rows comprising 40 available inflation and GDP growth observations. All 62 expected source responses were acquired.
**Data quality:** 60 / 60 trade slices passed the world-total reconciliation check. The maximum absolute difference in the partner/world ratio was 3.905e-08 (ratio units); the threshold is 0.02. The 48 comparable exposure scores exclude the 12 baseline-year rows, because a prior year is not in scope.

## 2024 priority ranking

The baseline score identifies investigation priorities, not a probability of disruption. The illustrative 30% scenario loss is the reduction in the largest reported partner category without substitution. USD values are nominal.
| Rank | Economy | Product | Top reported category | Top share | YoY | Score / 100 | 30% scenario (USD m) |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | United States | Wheat and meslin (1001) | Canada | 90.7% | -12.5% | 85.06 | 213.4 |
| 2 | Japan | Electronic integrated circuits (8542) | Other Asia, nes | 58.8% | -19.3% | 78.42 | 4,085.1 |
| 3 | India | Wheat and meslin (1001) | Australia | 86.0% | +25.1% | 75.10 | 10.3 |
| 4 | Japan | Wheat and meslin (1001) | Canada | 39.4% | -12.6% | 67.18 | 200.6 |
| 5 | India | Electronic integrated circuits (8542) | China | 45.0% | +22.0% | 60.73 | 3,162.0 |
| 6 | Germany | Wheat and meslin (1001) | Czechia | 39.9% | -3.2% | 59.07 | 178.0 |
| 7 | Germany | Electronic integrated circuits (8542) | Other Asia, nes | 22.6% | -25.2% | 44.62 | 1,278.1 |
| 8 | United States | Electronic integrated circuits (8542) | Other Asia, nes | 28.1% | +12.0% | 38.54 | 3,406.5 |
| 9 | India | Packaged medicaments (3004) | Germany | 21.4% | -2.8% | 30.42 | 77.6 |
| 10 | Japan | Packaged medicaments (3004) | USA | 22.5% | -3.9% | 29.33 | 1,029.4 |
| 11 | Germany | Packaged medicaments (3004) | Ireland | 14.1% | +7.1% | 18.98 | 1,429.3 |
| 12 | United States | Packaged medicaments (3004) | India | 12.9% | +8.3% | 18.01 | 3,670.8 |

## Business interpretation

- US wheat and meslin had the highest baseline priority score (85.06/100). Canada accounted for 90.7% of reported non-world partner value; the 30% category shock translates into an illustrative $213.4 million reduction. Investigate diversification and supply continuity, but note that imports are only one part of national supply.
- Japanese electronic integrated circuits had the largest dollar scenario impact in the selected 2024 sample ($4.09 billion), and a baseline score of 78.42. Its largest reported partner category was “Other Asia, nes”; the source category must not be interpreted as a specific supplier or country. Further granularity is needed before procurement decisions.
- India's wheat heading scored 75.10 despite only about $40 million of reported 2024 imports. A high concentration score and a smaller dollar exposure can coexist; prioritize both dimensions rather than ranking by score alone.
- The 12 selected 2024 slices account for $254.77 billion of reported imports. Summing the hypothetical 30% shocks gives $18.74 billion. This assumes separate simultaneous category declines in all selected slices; it is not a forecast or global market loss.

## Robustness to scoring weights

Concentration-heavy weights (65/25/10) and recent-decline-heavy weights (30/25/45) were compared with the baseline (45/35/20). US wheat ranked first, first and second; Japanese circuits ranked second, third and first. Germany circuits shifted by up to four positions across weight sets. Use the score as a screening aid, and document why a weight policy is selected.

## Recommendations

1. Investigate top-ranked country/product combinations using finer HS classifications, origin-specific categories and actual procurement data.
2. Monitor concentration and dollar scenario separately.
3. Obtain actual supplier names, lead times, inventory, substitutions, contractual and capacity data before decisions.
4. Extend to monthly or event data only after validating their coverage and temporal alignment.

## Verification

The first release runs on SQLite; SQL schema and adapter for PostgreSQL, optional Docker/CI and Airflow orchestration are supplied but not executed here. The Python offline tests check normalization, grain, duplicates, reconciliation, score and scenario arithmetic, data snapshot parity and repeatable loading. Node tests check the dashboard's control logic using a DOM double. A Chromium smoke test additionally verified filters, scenario slider, actual CSV download, reset, drill-down, 2020 score suppression and a mobile viewport; desktop and mobile layouts were visually inspected. No forecasting, causal model, port-level impact or real client savings are asserted.

Source: UN Comtrade (annual HS merchandise imports); World Bank World Development Indicators. See the source manifest for query URLs, retrieval timestamps and hashes. All findings are computed from the actual source snapshot.
