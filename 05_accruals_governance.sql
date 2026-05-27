-- ============================================================
-- Accruals Management & Financial Controls / Governance
-- Maps to JD: "work alongside controllership to ensure governance 
-- and guardrails are in place"
-- ============================================================

-- 1. Accruals Closing Balance Summary with Risk Flags
SELECT
    date,
    country,
    accrual_type,
    ROUND(SUM(accrued_usd), 0)           AS total_accrued,
    ROUND(SUM(released_usd), 0)          AS total_released,
    ROUND(SUM(closing_balance_usd), 0)   AS closing_balance,
    COUNT(CASE WHEN status = 'Over_accrued'  THEN 1 END) AS over_accrued_count,
    COUNT(CASE WHEN status = 'Under_accrued' THEN 1 END) AS under_accrued_count,
    ROUND(SUM(closing_balance_usd) / NULLIF(SUM(accrued_usd),0) * 100, 2) AS utilization_rate_pct
FROM accruals
GROUP BY date, country, accrual_type
ORDER BY date, closing_balance DESC;

-- 2. Stale Accruals Detection (>3 months with growing balance)
WITH monthly_balances AS (
    SELECT
        country, accrual_type, date,
        SUM(closing_balance_usd) AS balance,
        LAG(SUM(closing_balance_usd),3) OVER (
            PARTITION BY country, accrual_type ORDER BY date
        ) AS balance_3m_ago
    FROM accruals
    GROUP BY country, accrual_type, date
)
SELECT *,
    ROUND(balance - balance_3m_ago, 0)   AS balance_change_3m,
    CASE WHEN balance > balance_3m_ago AND balance > 5000 THEN 'STALE_REVIEW_REQUIRED'
         ELSE 'OK' END                   AS governance_flag
FROM monthly_balances
WHERE balance_3m_ago IS NOT NULL
  AND balance > balance_3m_ago
ORDER BY balance_change_3m DESC
LIMIT 30;

-- 3. Month-End Close Readiness Dashboard
SELECT
    date,
    COUNT(DISTINCT country)                           AS countries_reported,
    COUNT(DISTINCT accrual_type)                      AS accrual_types,
    ROUND(SUM(accrued_usd), 0)                        AS total_accrued,
    ROUND(SUM(released_usd), 0)                       AS total_released,
    ROUND(SUM(closing_balance_usd), 0)                AS net_balance,
    COUNT(CASE WHEN status = 'Over_accrued'  THEN 1 END) AS over_accrued_items,
    COUNT(CASE WHEN status = 'Under_accrued' THEN 1 END) AS under_accrued_items,
    COUNT(CASE WHEN status = 'On_track'      THEN 1 END) AS on_track_items,
    ROUND(COUNT(CASE WHEN status='On_track' THEN 1 END)*100.0/COUNT(*), 1) AS on_track_pct
FROM accruals
GROUP BY date
ORDER BY date;

-- 4. Accrual Release Timing Analysis (over vs under by type)
SELECT
    accrual_type,
    country,
    ROUND(AVG(accrued_usd), 2)                                  AS avg_accrued,
    ROUND(AVG(released_usd), 2)                                 AS avg_released,
    ROUND(AVG(closing_balance_usd), 2)                          AS avg_balance,
    ROUND(AVG(released_usd) / NULLIF(AVG(accrued_usd),0)*100,1) AS avg_release_rate_pct,
    SUM(CASE WHEN status='Over_accrued'  THEN 1 ELSE 0 END)     AS over_accrued_months,
    SUM(CASE WHEN status='Under_accrued' THEN 1 ELSE 0 END)     AS under_accrued_months
FROM accruals
GROUP BY accrual_type, country
ORDER BY accrual_type, avg_balance DESC;
