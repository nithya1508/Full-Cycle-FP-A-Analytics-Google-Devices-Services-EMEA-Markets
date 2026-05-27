-- ============================================================
-- Partner Economics & Retail/Carrier Agreement Analysis
-- Maps to JD: "inform the economics and risk management of 
-- retail/carrier agreements, including pricing and promotional strategy"
-- ============================================================

-- 1. Country-level Gross Profit Waterfall (monthly)
SELECT
    date,
    country,
    SUM(gross_revenue_usd)                          AS total_revenue,
    SUM(cogs_usd)                                   AS total_cogs,
    SUM(promo_spend_usd)                            AS total_promo,
    SUM(channel_fee_usd)                            AS total_channel_fees,
    SUM(gross_profit_usd)                           AS gross_profit,
    ROUND(SUM(gross_profit_usd) / NULLIF(SUM(gross_revenue_usd),0) * 100, 2) AS gp_margin_pct
FROM partner_economics
GROUP BY date, country
ORDER BY date, gp_margin_pct DESC;

-- 2. Partner-Level Profitability Ranking (full period)
SELECT
    partner,
    partner_type,
    COUNT(DISTINCT country)                         AS countries_active,
    SUM(units_sold)                                 AS total_units,
    ROUND(AVG(asp_usd), 2)                          AS avg_asp,
    SUM(gross_revenue_usd)                          AS total_revenue,
    SUM(gross_profit_usd)                           AS total_gp,
    ROUND(SUM(gross_profit_usd) / NULLIF(SUM(gross_revenue_usd),0) * 100, 2) AS gp_margin_pct,
    ROUND(SUM(promo_spend_usd) / NULLIF(SUM(gross_revenue_usd),0) * 100, 2) AS promo_intensity_pct
FROM partner_economics
GROUP BY partner, partner_type
ORDER BY total_gp DESC;

-- 3. Device Portfolio Mix by Country (units & revenue share)
SELECT
    country,
    device,
    SUM(units_sold)                                                         AS units,
    SUM(gross_revenue_usd)                                                  AS revenue,
    ROUND(SUM(gross_revenue_usd) / SUM(SUM(gross_revenue_usd)) OVER (PARTITION BY country) * 100, 2) AS rev_share_pct,
    ROUND(AVG(gp_margin_pct), 2)                                           AS avg_gp_margin
FROM partner_economics
GROUP BY country, device
ORDER BY country, rev_share_pct DESC;

-- 4. Promo Spend Efficiency: Revenue per $1 of Promo
SELECT
    partner_type,
    partner,
    country,
    ROUND(SUM(promo_spend_usd), 0)                      AS total_promo_usd,
    ROUND(SUM(gross_revenue_usd), 0)                    AS total_revenue_usd,
    ROUND(SUM(gross_revenue_usd) / NULLIF(SUM(promo_spend_usd), 0), 2) AS revenue_per_promo_dollar,
    ROUND(SUM(gross_profit_usd) / NULLIF(SUM(promo_spend_usd), 0), 2)  AS gp_per_promo_dollar
FROM partner_economics
GROUP BY partner_type, partner, country
HAVING SUM(promo_spend_usd) > 0
ORDER BY gp_per_promo_dollar DESC
LIMIT 25;

-- 5. YoY Partner Performance (flag at-risk partners)
WITH yearly AS (
    SELECT
        partner,
        EXTRACT(YEAR FROM date)   AS yr,
        SUM(gross_revenue_usd)    AS revenue,
        SUM(gross_profit_usd)     AS gp
    FROM partner_economics
    GROUP BY partner, EXTRACT(YEAR FROM date)
),
yoy AS (
    SELECT
        a.partner,
        a.yr                                                AS current_year,
        a.revenue                                           AS curr_revenue,
        b.revenue                                           AS prev_revenue,
        ROUND((a.revenue - b.revenue) / NULLIF(b.revenue,0) * 100, 2) AS revenue_growth_pct,
        ROUND((a.gp - b.gp) / NULLIF(b.gp,0) * 100, 2)               AS gp_growth_pct
    FROM yearly a
    LEFT JOIN yearly b ON a.partner = b.partner AND a.yr = b.yr + 1
)
SELECT *,
    CASE WHEN revenue_growth_pct < -10 THEN 'AT_RISK'
         WHEN revenue_growth_pct < 0   THEN 'DECLINING'
         WHEN revenue_growth_pct < 10  THEN 'STABLE'
         ELSE 'GROWING' END           AS partner_health
FROM yoy
WHERE current_year = 2024
ORDER BY revenue_growth_pct;
