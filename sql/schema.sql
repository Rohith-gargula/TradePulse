-- Warehouse tables: one row per reported partner category and importer/product/year.
CREATE TABLE IF NOT EXISTS dim_reporter (
 reporter_code INTEGER PRIMARY KEY,
 iso3 VARCHAR(3) NOT NULL UNIQUE,
 name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dim_product (
 hs_code VARCHAR(4) PRIMARY KEY,
 product_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dim_partner (
 partner_code INTEGER PRIMARY KEY,
 partner_iso TEXT,
 partner_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_trade (
 reporter_code INTEGER NOT NULL REFERENCES dim_reporter(reporter_code),
 hs_code VARCHAR(4) NOT NULL REFERENCES dim_product(hs_code),
 year INTEGER NOT NULL,
 partner_code INTEGER NOT NULL REFERENCES dim_partner(partner_code),
 value_usd DOUBLE PRECISION NOT NULL CHECK(value_usd >= 0),
 hs_classification TEXT NOT NULL,
 PRIMARY KEY (reporter_code, hs_code, year, partner_code)
);
CREATE TABLE IF NOT EXISTS fact_macro (
 reporter_code INTEGER NOT NULL REFERENCES dim_reporter(reporter_code),
 year INTEGER NOT NULL,
 inflation_pct DOUBLE PRECISION,
 gdp_growth_pct DOUBLE PRECISION,
 PRIMARY KEY (reporter_code, year)
);
CREATE TABLE IF NOT EXISTS fact_slice (
 reporter_code INTEGER NOT NULL REFERENCES dim_reporter(reporter_code),
 hs_code VARCHAR(4) NOT NULL REFERENCES dim_product(hs_code),
 year INTEGER NOT NULL,
 source_rows INTEGER NOT NULL,
 source_status TEXT NOT NULL,
 source_sha256 TEXT NOT NULL,
 retrieved_at_utc TEXT NOT NULL,
 PRIMARY KEY (reporter_code, hs_code, year)
);
CREATE INDEX IF NOT EXISTS idx_trade_partner ON fact_trade(partner_code, year);
