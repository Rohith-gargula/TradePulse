from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
EXPORTS = ROOT / "data" / "exports"
REPORTERS = {276: "DEU", 842: "USA", 392: "JPN", 699: "IND"}
PRODUCTS = {"8542": "Electronic integrated circuits", "3004": "Packaged medicaments", "1001": "Wheat and meslin"}
YEARS = tuple(range(2020, 2025))
INDICATORS = {"FP.CPI.TOTL.ZG": "inflation_pct", "NY.GDP.MKTP.KD.ZG": "gdp_growth_pct"}
