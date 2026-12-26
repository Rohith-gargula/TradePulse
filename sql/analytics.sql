DROP VIEW IF EXISTS v_exposure;
DROP VIEW IF EXISTS v_partner_mix;
CREATE VIEW v_partner_mix AS
WITH base AS (
 SELECT reporter_code, hs_code, year, partner_code, value_usd,
        SUM(value_usd) OVER (PARTITION BY reporter_code, hs_code, year) AS partner_total,
        ROW_NUMBER() OVER (PARTITION BY reporter_code, hs_code, year
                           ORDER BY value_usd DESC, partner_code) AS partner_rank
 FROM fact_trade WHERE partner_code <> 0 AND value_usd > 0
)
SELECT reporter_code, hs_code, year, partner_code, value_usd,
       partner_rank, value_usd / NULLIF(partner_total, 0) AS partner_share
FROM base;

CREATE VIEW v_exposure AS
WITH partners AS (
 SELECT reporter_code, hs_code, year, SUM(value_usd) AS partner_total,
        COUNT(*) AS partner_count,
        SUM(partner_share * partner_share) AS hhi,
        SUM(CASE WHEN partner_rank <= 3 THEN partner_share ELSE 0 END) AS top3_share,
        MAX(CASE WHEN partner_rank = 1 THEN partner_share END) AS top1_share,
        MAX(CASE WHEN partner_rank = 1 THEN partner_code END) AS top_partner_code,
        MAX(CASE WHEN partner_rank = 1 THEN value_usd END) AS top_partner_value
 FROM v_partner_mix
 GROUP BY reporter_code, hs_code, year
), base AS (
 SELECT s.reporter_code, r.iso3, r.name AS reporter_name, s.hs_code, d.product_name,
        s.year, w.value_usd AS world_import_usd, p.partner_total,
        p.partner_count, p.hhi, p.top3_share, p.top1_share, p.top_partner_code,
        q.partner_name AS top_partner, p.top_partner_value,
        p.partner_total / NULLIF(w.value_usd,0) AS coverage_ratio,
        CASE WHEN s.source_status <> 'RETRIEVED' THEN 'MISSING_SOURCE'
             WHEN s.source_rows = 0 THEN 'NO_RECORDS'
             WHEN w.value_usd IS NULL THEN 'MISSING_WORLD'
             WHEN w.value_usd <= 0 THEN 'ZERO_WORLD'
             WHEN p.partner_total IS NULL THEN 'NO_PARTNERS'
             WHEN ABS(p.partner_total / w.value_usd - 1.0) > 0.02 THEN 'RECONCILIATION_FAIL'
             ELSE 'PASS' END AS quality_status,
        m.inflation_pct, m.gdp_growth_pct, s.source_rows
 FROM fact_slice s
 JOIN dim_reporter r ON r.reporter_code=s.reporter_code
 JOIN dim_product d ON d.hs_code=s.hs_code
 LEFT JOIN fact_trade w ON w.reporter_code=s.reporter_code AND w.hs_code=s.hs_code AND w.year=s.year AND w.partner_code=0
 LEFT JOIN partners p ON p.reporter_code=s.reporter_code AND p.hs_code=s.hs_code AND p.year=s.year
 LEFT JOIN dim_partner q ON q.partner_code=p.top_partner_code
 LEFT JOIN fact_macro m ON m.reporter_code=s.reporter_code AND m.year=s.year
), lagged AS (
 SELECT *,
        LAG(year) OVER (PARTITION BY reporter_code, hs_code ORDER BY year) AS prior_year,
        LAG(world_import_usd) OVER (PARTITION BY reporter_code, hs_code ORDER BY year) AS prior_import,
        LAG(quality_status) OVER (PARTITION BY reporter_code, hs_code ORDER BY year) AS prior_quality
 FROM base
), components AS (
 SELECT *,
        CASE WHEN prior_year=year-1 AND prior_import>0 AND quality_status='PASS'
                       AND prior_quality='PASS'
             THEN (world_import_usd/prior_import-1.0) END AS yoy_change,
        CASE WHEN quality_status='PASS'
             THEN CASE WHEN hhi/0.25>1.0 THEN 1.0 ELSE hhi/0.25 END END AS concentration_component,
        CASE WHEN quality_status='PASS' THEN top1_share END AS dependency_component
 FROM lagged
), scored AS (
 SELECT *,
        CASE WHEN yoy_change IS NULL THEN NULL
             WHEN yoy_change>=0 THEN 0.0 WHEN yoy_change<=-0.30 THEN 1.0
             ELSE -yoy_change/0.30 END AS decline_component
 FROM components
)
SELECT reporter_code, iso3, reporter_name, hs_code, product_name, year,
       world_import_usd, partner_count, coverage_ratio, quality_status,
       CASE WHEN quality_status='PASS' THEN hhi END AS hhi,
       CASE WHEN quality_status='PASS' THEN top1_share END AS top1_share,
       CASE WHEN quality_status='PASS' THEN top3_share END AS top3_share,
       CASE WHEN quality_status='PASS' THEN top_partner END AS top_partner,
       yoy_change, inflation_pct, gdp_growth_pct, concentration_component,
       dependency_component, decline_component,
       CASE WHEN quality_status='PASS' AND decline_component IS NOT NULL
            THEN 100.0*(0.45*concentration_component+0.35*dependency_component+0.20*decline_component)
       END AS exposure_score,
       CASE WHEN quality_status='PASS' THEN 0.30*top_partner_value END AS stress_loss_usd,
       CASE WHEN quality_status='PASS' THEN 0.30*top_partner_value/NULLIF(world_import_usd,0) END AS stress_loss_share,
       source_rows
FROM scored;
