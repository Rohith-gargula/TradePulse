# TradePulse | Global Supply Chain Exposure Intelligence

![TradePulse project cover](https://raw.githubusercontent.com/Rohith-gargula/Rohith-gargula/main/gallery/TradePulse-cover.svg)

[![CI](https://github.com/Rohith-gargula/TradePulse/actions/workflows/ci.yml/badge.svg)](https://github.com/Rohith-gargula/TradePulse/actions/workflows/ci.yml)
## Overview
An end-to-end data analytics platform that analyses international trade dependency, import concentration and hypothetical supply chain disruptions.
## Key Achievements
- Processed 4,049 real-world international trade records.
- Successfully retrieved 62 source snapshots through REST APIs.
- Analysed 4 major economies and 3 critical product categories.
- Covered five years of historical data (2020–2024).
- Achieved 60/60 successful data reconciliation checks.
- Generated 48 comparable exposure scores.
- Passed all 20 automated Python tests in GitHub Actions, including PostgreSQL integration.
## Technology Stack
Python | SQL | SQLite | ETL | REST APIs | Data Modelling | Statistical Analysis | JavaScript | Business Intelligence
## Business Insights
The analysis identified US wheat imports as the highest-priority exposure category, with a screening score of 85.06/100 and 90.7% dependency on its largest reported trading partner category.
## Interactive Dashboard
[Launch Live Dashboard](https://rohith-gargula.github.io/TradePulse/)
<details>
<summary>View Dashboard Preview</summary>

![Dashboard Preview](docs/dashboard-preview.png)

</details>
## Architecture
Data Sources → Python ETL → Data Validation → SQL Warehouse → Business Analytics → Interactive Dashboard
## Data Sources
- UN Comtrade
- World Bank World Development Indicators
## Documentation
- [Technical Architecture and Methodology](TECHNICAL_README.md)
- [Measured Analytical Findings](docs/measured_findings.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Power BI Implementation Guide](docs/POWER_BI.md)
## Implementation Status
Python ETL, SQLite, advanced SQL analytics and the interactive dashboard are implemented and tested.
PostgreSQL compatibility is verified through automated integration testing. Apache Airflow and Docker deployment configurations are included.
Exposure scores are screening indicators, not predictions of future disruptions.
## Author
**Rohith Goud Gargula**
MSc Data Analytics and Artificial Intelligence
[LinkedIn](https://www.linkedin.com/in/rohith-gargula/)

## License
The original software code and documentation are licensed under the [MIT License](LICENSE), to the extent that the project author holds the relevant rights.
Third-party datasets are excluded from this software license and remain subject to their respective source terms.
