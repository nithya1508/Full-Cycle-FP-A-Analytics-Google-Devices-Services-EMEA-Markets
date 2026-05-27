-- ============================================================
-- Google Devices & Services EMEA Finance Analytics
-- Script 1: Schema Creation & Data Loading
-- Author: Nithyashree Babu | Google Finance Analyst Portfolio
-- ============================================================

CREATE TABLE IF NOT EXISTS partner_economics (
    date              DATE,
    country           VARCHAR(5),
    partner_type      VARCHAR(20),
    partner           VARCHAR(50),
    device            VARCHAR(50),
    units_sold        INTEGER,
    asp_usd           NUMERIC(12,2),
    gross_revenue_usd NUMERIC(14,2),
    cogs_usd          NUMERIC(14,2),
    promo_spend_usd   NUMERIC(14,2),
    channel_fee_usd   NUMERIC(14,2),
    gross_profit_usd  NUMERIC(14,2),
    gp_margin_pct     NUMERIC(8,2)
);

CREATE TABLE IF NOT EXISTS campaign_performance (
    date              DATE,
    country           VARCHAR(5),
    campaign_type     VARCHAR(30),
    spend_usd         NUMERIC(14,2),
    impressions       INTEGER,
    clicks            INTEGER,
    conversions       INTEGER,
    revenue_driven_usd NUMERIC(14,2),
    roas              NUMERIC(10,4),
    cpc_usd           NUMERIC(10,4),
    cvr_pct           NUMERIC(10,4)
);

CREATE TABLE IF NOT EXISTS budget_vs_actuals (
    date                       DATE,
    country                    VARCHAR(5),
    device                     VARCHAR(50),
    budget_usd                 NUMERIC(14,2),
    forecast_prev_month_usd    NUMERIC(14,2),
    actuals_usd                NUMERIC(14,2),
    variance_to_budget_usd     NUMERIC(14,2),
    variance_to_budget_pct     NUMERIC(8,2),
    variance_to_forecast_usd   NUMERIC(14,2)
);

CREATE TABLE IF NOT EXISTS accruals (
    date                DATE,
    country             VARCHAR(5),
    accrual_type        VARCHAR(40),
    accrued_usd         NUMERIC(14,2),
    released_usd        NUMERIC(14,2),
    closing_balance_usd NUMERIC(14,2),
    status              VARCHAR(20)
);
