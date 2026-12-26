-- 1. Highest exposure screening priorities, most recent analyzed year
WITH latest AS (SELECT MAX(year) AS yr FROM v_exposure),
ranked AS (
 SELECT reporter_name, product_name, year, exposure_score, top_partner,
        top1_share, yoy_change, stress_loss_usd,
        DENSE_RANK() OVER (ORDER BY exposure_score DESC) AS priority_rank
 FROM v_exposure WHERE year=(SELECT yr FROM latest) AND exposure_score IS NOT NULL
)
SELECT * FROM ranked ORDER BY priority_rank, reporter_name, product_name;

-- 2. Compare partner concentration over time (reports share changes in pp).
SELECT reporter_name, product_name, year, hhi, top1_share,
       100*(top1_share-LAG(top1_share) OVER
             (PARTITION BY reporter_code,hs_code ORDER BY year)) AS top1_share_change_pp
FROM v_exposure ORDER BY reporter_name, product_name, year;

-- 3. Top three reported partner categories by import share.
SELECT r.name AS reporter, d.product_name, p.year, q.partner_name,
       p.partner_rank, p.partner_share
FROM v_partner_mix p
JOIN dim_reporter r ON r.reporter_code=p.reporter_code
JOIN dim_product d ON d.hs_code=p.hs_code
JOIN dim_partner q ON q.partner_code=p.partner_code
JOIN v_exposure e ON e.reporter_code=p.reporter_code AND e.hs_code=p.hs_code AND e.year=p.year
WHERE p.partner_rank<=3 AND e.quality_status='PASS'
ORDER BY r.name,d.product_name,p.year,p.partner_rank;

-- 4. Data quality exceptions (not counted as zero-risk)
SELECT reporter_name,product_name,year,quality_status,coverage_ratio,source_rows
FROM v_exposure WHERE quality_status<>'PASS' ORDER BY reporter_name,product_name,year;

-- 5. Business continuity scenario: 30% decline in top partner-category imports
SELECT reporter_name,product_name,year,stress_loss_usd,stress_loss_share
FROM v_exposure WHERE year=(SELECT MAX(year) FROM v_exposure)
AND stress_loss_usd IS NOT NULL ORDER BY stress_loss_usd DESC;
