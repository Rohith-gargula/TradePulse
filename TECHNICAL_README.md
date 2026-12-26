# TradePulse | Global Trade Exposure Intelligence

A data analyst portfolio project for screening import exposure and supply-chain concentration across major economies. **This is country/product-level decision support, not shipment tracking, a live disruption detector, supplier due diligence or a predictive risk model.**


![TradePulse dashboard preview](docs/dashboard-preview.png)

## Business question

Which critical import categories merit deeper sourcing investigation, and how sensitive is a country/product pair to a decline in its largest reported partner category?

The first release analyses Germany, United States, Japan and India, three HS headings, and annual observations for 2020–2024. The dashboard ships with a complete verified **historical** snapshot and opens offline without Python or internet.

### Quick start — open the finished dashboard
Double-click `dashboard.html` in your extracted folder (Chrome, Edge or Firefox). Select year, importing economy and product; click a row to inspect the partner mix and history; adjust the hypothetical largest-partner shock; export filtered results.

### Rebuild from source data (Windows PowerShell)

Requires Python 3.10+ and internet access to UN Comtrade and World Bank. There are no mandatory third-party Python packages for the SQLite route.

```powershell
cd TradePulse
python -m venv .venv
.\.venv\Scripts\python.exe -m tradepulse.pipeline --fetch
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
start dashboard.html
```

If `python` is unavailable, install Python and enable its PATH entry. Run from the extracted project root. Acquisition caches each successful response; if an API returns HTTP 429 or another temporary error, wait and rerun `python -m tradepulse.pipeline --fetch`. Do not bypass the provider's limits. The default build fails if any trade snapshot is missing. For an explicitly incomplete analysis, use `--fetch --allow-partial`; unavailable trade slices are flagged and not treated as zeros. If a valid snapshot is corrupt or its grain is wrong, validation fails.

For a reproducible rebuild from existing raw cache: `python -m tradepulse.pipeline`. For a deliberate fresh retrieval: `python -m tradepulse.pipeline --refresh`. Revisions can change historical results; the manifest records source URL, retrieval time and content SHA-256 per snapshot.

### Project architecture

```mermaid
flowchart LR
    A[UN Comtrade annual imports] --> C[Python API extraction]
    B[World Bank WDI] --> C
    C --> D[Raw JSON cache + checksums]
    D --> E[Schema, grain and value validation]
    E --> F[(SQLite or PostgreSQL)]
    F --> G[SQL CTEs + window functions]
    G --> H[Exposure and quality views]
    H --> I[Derived CSV + snapshot manifest]
    H --> J[HTML dashboard + scenario analysis]
    I --> K[Power BI import]
```

### Scope

| Dimension | Scope |
|---|---|
| Reporters | Germany (276), United States (842), Japan (392), India (699) — UN Comtrade codes |
| Products | HS 8542, electronic integrated circuits; HS 3004, packaged medicaments; HS 1001, wheat and meslin |
| Period | Annual 2020–2024 |
| Flow | Import, merchandise only |
| Trade partner | Reported partner category (country, territory, special or unspecified category) |
| Measure | Primary trade value, current US dollars |
| Macro context | World Bank annual CPI inflation and real GDP growth for reporting economies |
| Grain | Reporter × HS code × year × partner category; world totals separate from shares |

### Data pipeline
1. Fetch bounded UN Comtrade public preview queries (one reporter, product and year per query), ensuring response count is below the 500-record preview limit. Download World Bank WDI series in scoped queries.
2. Persist raw JSON with retrieval timestamp, exact URL and response checksum; refuse inconsistent checksums, duplicate keys, invalid numerics and incorrect grain.
3. Load dimensional tables and fact tables inside a transaction. The schema contains foreign keys, composite primary keys and a trade partner/year index.
4. Calculate partner rankings, concentration, import growth and exposure components with SQL CTEs, window aggregates and LAG.
5. Export derived BI-ready metrics, ranked shares, sensitivity results, a quality audit and source manifest, plus a self-contained HTML dashboard.

### Warehouse design

| Table | Grain |
|---|---|
| dim_reporter | UN Comtrade reporter code |
| dim_partner | UN Comtrade partner code (including world code 0) |
| dim_product | HS heading |
| fact_trade | Reporter, product, year, partner category |
| fact_slice | Expected reporter, product, year with source evidence |
| fact_macro | Reporter, year |
| v_partner_mix | Non-world positive trade partner shares |
| v_exposure | Reporter, product, year, quality and analytics |

### Methodology

For a passing slice, normalize partner shares by the sum of positive non-world partner values. The reported world total is not counted as another partner. Reconciliation passes when the summed non-world values are within 2% of the reported world total. The tolerance is a project-specific data quality rule, not a UN rule.

- **HHI** = sum of squared partner-category shares; dashboard expresses it as 0–10,000. It is a concentration metric, not a market competition/legal assessment.
- **Top-one / top-three shares** = sum of the corresponding largest recorded shares.
- **YoY import growth** = current world import value / previous calendar year's world import value minus one. Both years must pass reconciliation. Nominal USD changes can reflect price, exchange rate, demand or volume effects.
- **Screening exposure score (0–100):** 100 × (0.45 × concentration + 0.35 × largest-partner share + 0.20 × recent-decline component). Concentration = min(HHI / 0.25, 1); recent-decline = min(max(-YoY / 0.30, 0), 1). The thresholds and weights are transparent design choices, not calibrated risk probabilities.
- **Scenario loss:** hypothetical top-partner-category reduction (30% default) × its recorded value; assumes no substitution, recovery, inventory buffer or price change. This is a scenario arithmetic exercise, not a forecast.
- **Sensitivity:** recalculate latest-year priorities with 65/25/10 and 30/25/45 weight sets; compare rank ranges. Ties use dense ranks rounded at 1e-9. Macroeconomic context is shown separately and not included in the score.

The first year lacks a prior-year comparison and is deliberately not scored. All scores and scenario metrics are suppressed for invalid slices; a zero value is not a substitute for missing data.

### Evidence and results

See [measured findings](docs/measured_findings.md), [Power BI guide](docs/POWER_BI.md), [interview guide](docs/INTERVIEW.md), and `data/exports/build_summary.json`. All snapshot figures come from the executed pipeline, not invented demonstration transactions.

### PostgreSQL option

Use a **dedicated disposable/project database**. The ETL fully refreshes the tables in the `tradepulse` schema, not unrelated schemas. Install the database driver:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-postgres.txt
$env:TRADEPULSE_DSN = "postgresql://tradepulse:YOUR_PASSWORD@localhost:5432/tradepulse"
.\.venv\Scripts\python.exe -m tradepulse.pipeline --fetch --postgres
```

Or use Docker Compose: copy `.env.example` to `.env`, replace the password with a strong unique alphanumeric password (or properly URL-encode special characters in the connection string), run `docker compose up -d db`, then `docker compose run --rm etl`. Do not commit credentials. Docker and the PostgreSQL execution path are supplied for local use; the current execution workspace could not start a database server because local sockets were restricted.

### Automation
- `.github/workflows/ci.yml`: repeatable offline unit tests and PostgreSQL integration test on GitHub Actions, plus dashboard JavaScript logic test.
- `dags/tradepulse_monthly.py`: optional Airflow 2.10 DAG for monthly refresh. Place this DAG in an Airflow DAG folder and make the project available on the scheduler/worker PYTHONPATH. Set `TRADEPULSE_DSN` for PostgreSQL, otherwise SQLite. Ensure the project and cache are on a shared writable volume; use a single worker/cache to avoid concurrent refreshes. The DAG is provided but not executed in this workspace.
- `sql/analyst_queries.sql`: standalone analytical SQL examples.

### Source attribution and limitations

- [UN Comtrade](https://comtradeplus.un.org/) — annual reported imports; API documentation and source queries recorded in the manifest. [Data use policy](https://uncomtrade.org/docs/policy-on-comtrade-data-use/) and [re-dissemination guidance](https://uncomtrade.org/docs/re-dissemination-of-data/).
- [World Bank World Development Indicators](https://data.worldbank.org/) — FP.CPI.TOTL.ZG, NY.GDP.MKTP.KD.ZG. [API documentation](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581).
- Source responses aren't included or committed; the downloadable snapshot contains selected derived metrics and transformed partner shares. Review source usage terms before redistributing any raw data. Source records can be reacquired by the provided pipeline. No API keys are embedded.
- HS as-reported classifications and trade definitions may be revised; comparisons across years require attention to classification version. The underlying records retain the HS classification code.
- Aggregated country/territory/non-specified categories are not supplier identities. No port-level, shipment, delivery delay, geopolitical event, company procurement or inventory data were used. No causal inference or forecasting is claimed.
- Scope is 4 reporting economies and 3 product groups, not all global trade.
- Power BI setup guide and CSVs are included. A native .pbix file and Airflow deployment were not created in this environment. The HTML dashboard was tested in Chromium at desktop and mobile widths.

### Repository layout
```
TradePulse/
  tradepulse/        # Python ingestion, validation, warehouse, sensitivity, pipeline
  sql/               # schema, analytics views, analyst queries
  data/exports/      # derived snapshot, quality audit, sensitivity and provenance
  data/raw/          # local retrieval cache (ignored by Git)
  docs/              # dashboard template, findings, Power BI and interview guides
  tests/             # offline and optional PostgreSQL / front-end logic tests
  dags/              # optional Airflow DAG
  .github/workflows/ # CI
  dashboard.html     # standalone interactive dashboard; open directly
  Dockerfile
  compose.yaml
```
