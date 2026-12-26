# Power BI Desktop implementation guide

The HTML dashboard is already built. These steps let you reproduce an enterprise-style Power BI report using the derived, verified CSVs; no native .pbix file is supplied.

## 1. Load and model

In Power BI Desktop, Get Data → Text/CSV. Import:
- `exposure_metrics.csv` (one row by reporter, HS code, year)
- `top_partner_shares.csv` (up to five rows per same slice)
- `score_sensitivity.csv` (latest year ranked scores)
- `quality_audit.csv` (optional QA detail)
- `source_manifest.csv` (optional provenance)

Use extracted project's `data/exports` folder. Rename the first table `Exposure`, then `Partners`, `Sensitivity`, `Quality`, `Sources`. Keep HS code and ISO3 as text and year as whole number. Set all USD columns to Decimal Number; set shares, HHI and YoY to Decimal Number and format shares/YoY as Percentage. CPI and GDP values are already percentage points (e.g. 2.95 means 2.95%); do not apply the Percentage format to them directly.

In Power Query add a slice key to Exposure, Partners, Sensitivity and Quality using:
```powerquery
[iso3] & "|" & Text.From([hs_code]) & "|" & Text.From([year])
```
Create 1-to-many relationships Exposure[SliceKey] → Partners[SliceKey] and Exposure[SliceKey] → Sensitivity[SliceKey] (single filter direction); the latter is unique in both tables, so set a 1:1 or use the sensitivity table separately. Avoid ambiguous bidirectional relationships. Slicers from Exposure propagate to the partner rows. Keep Sources disconnected.

## 2. DAX measures
```dax
Selected Imports USD = SUM(Exposure[world_import_usd])
Highest Exposure Score = MAX(Exposure[exposure_score])
Scored Slices = COUNT(Exposure[exposure_score])
Passing Slices =
CALCULATE(COUNTROWS(Exposure), Exposure[quality_status] = "PASS")
Expected Slices = COUNTROWS(Exposure)
Validated Slice Rate = DIVIDE([Passing Slices], [Expected Slices])
Baseline Stress USD = SUM(Exposure[stress_loss_usd])
Shock Parameter = GENERATESERIES(10, 60, 5)
Selected Shock = SELECTEDVALUE('Shock Parameter'[Value], 30)
Scenario Loss USD = [Baseline Stress USD] * DIVIDE([Selected Shock], 30)
```
Create Shock Parameter as a **calculated table**, not a measure; leave it disconnected. Add [Value] slicer, single select. Do not aggregate individual exposure scores by SUM or average across product totals as if the score were dollar-weighted.

## 3. Report pages

**Exposure overview:** year (single-select, default 2024), country and product slicers; cards for selected imports, max exposure, passing slices and scenario loss. Matrix with reporter, product, largest partner, share, YoY, exposure score, scenario loss and quality. Conditional format score using a sequential colour scale.

**Concentration drilldown:** clustered bar chart with Partners[partner_name] and partner_share (filter to one Exposure slice). Trend chart of world_import_usd and exposure_score over years for a single reporter/product. Use separate charts or scales to avoid mixing USD with scores.

**Data reliability:** count of expected vs passing slices, audit table, source manifest timestamps; filter failed records rather than silently dropping them.

**Sensitivity:** latest-year table with baseline, concentration-heavy and decline-heavy ranks and rank range. Make weight changes transparent. Add a tooltip explaining model limits: score is heuristic and not a probability; scenarios assume no replacement.

## 4. Validate
Set 2024, All economies, All products: 12 slices and 12 passing. The historical snapshot has 60 passing slices, 48 scored (2020 is baseline only). The source snapshot has 4,049 trade records. Compare the Power BI card with the HTML dashboard and `build_summary.json`. Set shock to 30%, then 60%: scenario dollar impact should double, while exposure score remains unchanged.

For the CV, only list Power BI report development after you have built and tested the .pbix yourself using these instructions.
