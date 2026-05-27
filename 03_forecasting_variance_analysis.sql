-- ============================================================
-- Forecasting, Budget Management & Variance Analysis
-- Maps to JD: "monthly forecasting and accruals, budget management
-- and financial planning"
-- ============================================================

-- 1. Monthly Variance Summary: Budget vs Actuals vs Prior Forecast
SELECT
    date,
    country,
    SUM(budget_usd)                                        AS total_budget,
    SUM(actuals_usd)                                       AS total_actuals,
    SUM(forecast_prev_month_usd)                           AS prior_forecast,
    SUM(variance_to_budget_usd)                            AS variance_vs_budget,
    ROUND(AVG(variance_to_budget_pct), 2)                  AS avg_variance_pct,
    SUM(variance_to_forecast_usd)                          AS variance_vs_forecast,
    CASE
        WHEN ABS(AVG(variance_to_budget_pct)) > 10 THEN 'NEEDS_REVIEW'
        WHEN ABS(AVG(variance_to_budget_pct)) > 5  THEN 'MONITOR'
        ELSE 'ON_TRACK'
    END                                                    AS flag
FROM budget_vs_actuals
GROUP BY date, country
ORDER BY date, ABS(AVG(variance_to_budget_pct)) DESC;

-- 2. Forecast Accuracy Score by Country (MAPE)
WITH mape AS (
    SELECT
        country,
        AVG(ABS(variance_to_budget_pct))                   AS mape_vs_budget,
        AVG(ABS(variance_to_forecast_usd / NULLIF(actuals_usd,0)) * 100) AS mape_vs_prior_forecast
    FROM budget_vs_actuals
    GROUP BY country
)
SELECT *,
    ROUND(100 - mape_vs_budget, 2)           AS budget_accuracy_pct,
    ROUND(100 - mape_vs_prior_forecast, 2)   AS forecast_accuracy_pct,
    RANK() OVER (ORDER BY mape_vs_budget)    AS accuracy_rank
FROM mape
ORDER BY accuracy_rank;

-- 3. Device-Level Spend Trend: Rolling 3-Month Average
SELECT
    date,
    device,
    SUM(actuals_usd)                                                           AS monthly_actuals,
    AVG(SUM(actuals_usd)) OVER (
        PARTITION BY device
        ORDER BY date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    )                                                                          AS rolling_3m_avg,
    SUM(actuals_usd) - LAG(SUM(actuals_usd)) OVER (PARTITION BY device ORDER BY date) AS mom_change
FROM budget_vs_actuals
GROUP BY date, device
ORDER BY device, date;

-- 4. Cumulative Budget Tracking (YTD Pacing)
SELECT
    date,
    country,
    SUM(budget_usd)                                                AS monthly_budget,
    SUM(actuals_usd)                                               AS monthly_actuals,
    SUM(SUM(budget_usd))  OVER (PARTITION BY country, EXTRACT(YEAR FROM date) ORDER BY date) AS ytd_budget,
    SUM(SUM(actuals_usd)) OVER (PARTITION BY country, EXTRACT(YEAR FROM date) ORDER BY date) AS ytd_actuals,
    ROUND(
        SUM(SUM(actuals_usd)) OVER (PARTITION BY country, EXTRACT(YEAR FROM date) ORDER BY date) /
        NULLIF(SUM(SUM(budget_usd)) OVER (PARTITION BY country, EXTRACT(YEAR FROM date) ORDER BY date), 0)
        * 100, 2
    )                                                              AS ytd_budget_utilization_pct
FROM budget_vs_actuals
GROUP BY date, country
ORDER BY country, date;

-- 5. Scenario Modelling: Impact of ±10% Revenue Variance
WITH base AS (
    SELECT
        country,
        SUM(actuals_usd) AS actuals,
        SUM(budget_usd)  AS budget
    FROM budget_vs_actuals
    WHERE EXTRACT(YEAR FROM date) = 2024
    GROUP BY country
)
SELECT
    country,
    ROUND(actuals, 0)                      AS base_actuals,
    ROUND(actuals * 0.90, 0)              AS bear_case_minus10pct,
    ROUND(actuals * 1.10, 0)              AS bull_case_plus10pct,
    ROUND(actuals - budget, 0)            AS current_variance,
    ROUND((actuals * 0.90) - budget, 0)   AS bear_variance,
    ROUND((actuals * 1.10) - budget, 0)   AS bull_variance
FROM base
ORDER BY actuals DESC;
