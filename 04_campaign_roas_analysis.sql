-- ============================================================
-- Campaign Performance & ROAS / Incrementality Analysis
-- Maps to JD: "surface insights and recommendations on country,
-- partner and campaign performance"
-- ============================================================

-- 1. Campaign ROAS by Country & Type
SELECT
    country,
    campaign_type,
    ROUND(SUM(spend_usd), 0)           AS total_spend,
    SUM(conversions)                   AS total_conversions,
    ROUND(SUM(revenue_driven_usd), 0)  AS total_revenue_driven,
    ROUND(AVG(roas), 2)                AS avg_roas,
    ROUND(SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd),0), 2) AS blended_roas,
    ROUND(AVG(cvr_pct), 3)             AS avg_cvr_pct,
    ROUND(AVG(cpc_usd), 2)             AS avg_cpc
FROM campaign_performance
GROUP BY country, campaign_type
ORDER BY blended_roas DESC;

-- 2. Top Performing Campaign x Country Combos (ROAS > 4x threshold)
SELECT
    campaign_type,
    country,
    ROUND(SUM(spend_usd), 0)          AS spend,
    ROUND(SUM(revenue_driven_usd), 0) AS revenue,
    ROUND(SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd), 0), 2) AS roas,
    DENSE_RANK() OVER (PARTITION BY campaign_type ORDER BY 
        SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd),0) DESC) AS roas_rank_in_campaign
FROM campaign_performance
GROUP BY campaign_type, country
HAVING SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd), 0) > 4.0
ORDER BY roas DESC;

-- 3. Spend Efficiency Trend: Monthly ROAS Trajectory per Campaign
SELECT
    date,
    campaign_type,
    ROUND(SUM(spend_usd), 0)                                                       AS monthly_spend,
    ROUND(SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd),0), 2)                  AS monthly_roas,
    ROUND(AVG(SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd),0)) OVER (
        PARTITION BY campaign_type ORDER BY date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2)                                                                          AS rolling_3m_roas
FROM campaign_performance
GROUP BY date, campaign_type
ORDER BY campaign_type, date;

-- 4. Budget Allocation Recommendation Model
-- (rank campaigns by marginal ROAS, flag over/under-invested)
WITH campaign_metrics AS (
    SELECT
        campaign_type,
        SUM(spend_usd)                                              AS total_spend,
        SUM(revenue_driven_usd) / NULLIF(SUM(spend_usd), 0)        AS roas,
        SUM(conversions)                                            AS total_conv
    FROM campaign_performance
    GROUP BY campaign_type
),
ranked AS (
    SELECT *,
        PERCENT_RANK() OVER (ORDER BY roas)                         AS roas_percentile,
        total_spend / SUM(total_spend) OVER ()                      AS current_share
    FROM campaign_metrics
)
SELECT
    campaign_type,
    ROUND(total_spend, 0)              AS current_spend,
    ROUND(roas, 2)                     AS roas,
    ROUND(current_share * 100, 1)      AS current_budget_share_pct,
    ROUND(roas_percentile * 100, 0)    AS roas_percentile,
    CASE
        WHEN roas_percentile > 0.75 AND current_share < 0.20 THEN 'INCREASE_INVESTMENT'
        WHEN roas_percentile < 0.25 AND current_share > 0.15 THEN 'REDUCE_INVESTMENT'
        ELSE 'MAINTAIN'
    END                                AS recommendation
FROM ranked
ORDER BY roas DESC;
