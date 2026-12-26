# Technical interview and portfolio guide

## 30-second pitch
TradePulse combines real UN Comtrade annual merchandise trade and World Bank macroeconomic data to screen country-level import exposure across three critical HS product groups and four reporting economies. The Python ingestion layer creates provenance-checked raw snapshots, while a relational SQL warehouse uses CTEs, window functions, reconciliation checks and explainable exposure scores to produce a reproducible management dashboard.

## Questions to prepare

**Why not sum World and partner values?** World is a total, not an additional partner. It is used to reconcile the partner sum. Shares are normalized by the positive non-world partner total.

**What does HHI capture?** Squared partner-category shares give more weight to large categories. It measures concentration, not supplier count or probability of failure.

**Why use an exposure score?** It provides a reproducible screening ordering using multiple signals. The weights and scaling thresholds are explicit project choices. We test weight sensitivity and do not claim empirical risk probabilities.

**How did you avoid incomplete data?** Each bounded request must match the requested grain and stay below the preview limit. The pipeline checks content hashes, row counts, uniqueness, non-negative trade values, referential integrity and reconciliation. Missing sources fail the default build; partial builds explicitly flag missing slices. No fabricated records were added.

**Why no 2020 score?** YoY requires a passing prior calendar year; 2020 is a historical baseline. Missing/failed prior comparisons prevent a score.

**How does the pipeline handle reruns?** Cached raw snapshots skip completed API requests; the warehouse replaces its project tables transactionally; primary keys prevent duplicate facts. Refresh requests retrieve new versions and retain explicit source provenance.

**What is scenario loss?** The user-adjustable percentage applied to the largest reported partner category's imports. It is not expected loss, expected profit or guaranteed disruption magnitude. It ignores substitution, inventory and dynamic pricing.

**Why SQL window functions?** ROW_NUMBER ranks partners within each slice, SUM OVER normalizes shares, and LAG obtains prior annual imports. The derived views make the calculations reusable by downstream BI tools.

**What would you implement next?** A monthly-grain extension, commodity classification crosswalk, procurement-specific inventory/lead-time and substitution data, a calibrated model validated against observed disruptions, a governed scheduled deployment, and native Power BI report.

**What is personally important to understand?** Demonstrate the API parameters and warehouse grain, explain the quality gate, hand-calculate one score, compare alternative ranking weights and adjust a scenario in the dashboard. Run the tests on your machine before claiming implementation.

## CV-ready example (after reviewing and reproducing)

**TradePulse | Global Supply Chain Exposure Intelligence — Personal Portfolio Project**
- Built a reproducible Python ETL pipeline integrating UN Comtrade and World Bank APIs, processing 4,049 historical trade records across four economies, three critical HS headings and five annual periods.
- Developed SQL dimensional modelling and analytical queries using CTEs, window functions and data reconciliation to generate 60 validated exposure slices and 48 comparable scores.
- Developed an interactive dashboard with configurable partner disruption scenarios, drilldowns, score sensitivity analysis, CSV exports and automated validation tests.

Use the PostgreSQL, Airflow, Docker and Power BI keywords as implemented skills only after successfully running those integrations. Do not claim real business savings, client deployment, forecasting accuracy or individual professional experience from this project.

## LinkedIn description
TradePulse is an international trade exposure intelligence portfolio project that combines Python ETL, relational data modelling, advanced SQL analytics and a standalone interactive decision-support dashboard. It screens historical import concentration, recent import-value declines and hypothetical partner-category shocks using actual UN Comtrade and World Bank data. Transparent data quality gates and weight sensitivity make the approach reproducible and interpretable.

## Demo sequence (5 minutes)
1. Explain the business question and historical scope.
2. Open dashboard.html; review four KPI cards for 2024.
3. Compare two economy/product pairs; select a row for historical trend and partner mix.
4. Change shock from 30% to 60%; show impact changes without changing exposure score.
5. Show SQL warehouse and source manifest; run tests; discuss limitations and next steps.
