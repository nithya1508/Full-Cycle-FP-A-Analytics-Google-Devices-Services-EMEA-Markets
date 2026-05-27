# Google Devices & Services EMEA — Finance Analytics Portfolio

**Role Target:** Financial Analyst, Devices & Services EMEA | Google  
**Author:** Nithyashree Babu | MSc Business Analytics, University of Leeds  
**Stack:** Python · SQL · pandas · scikit-learn · matplotlib

---

## Project Overview

End-to-end FP&A analytics system mirroring the Google Devices & Services EMEA Finance function. Built to demonstrate every technical and analytical competency in the JD:

| JD Requirement | This Project |
|---|---|
| Full-cycle FP&A: budgeting, forecasting, variance analysis | `sql/03` · `python/01` |
| Retail/carrier partner economics & pricing strategy | `sql/02` · `python/02` |
| ROAS & incrementality analysis | `sql/04` · `python/03` |
| Accruals management & governance guardrails | `sql/05` · `python/04` |
| Executive dashboards & data infrastructure | `python/05` · `dashboard/` |
| SQL + Python tooling (SAP, BigQuery-compatible) | All SQL files |

---

## Repository Structure

```
google_finance_project/
├── data/
│   ├── generate_data.py          # Synthetic EMEA dataset generator
│   ├── partner_economics.csv     # 6,303 rows: partner x device x country
│   ├── campaign_performance.csv  # 1,440 rows: campaign ROAS data
│   ├── budget_vs_actuals.csv     # 1,440 rows: FP&A variance data
│   └── accruals.csv              # 357 rows: accrual lifecycle data
│
├── sql/
│   ├── 01_schema_and_load.sql              # DDL schema
│   ├── 02_partner_economics_analysis.sql   # GP waterfall, partner ranking
│   ├── 03_forecasting_variance_analysis.sql # Variance, MAPE, scenario models
│   ├── 04_campaign_roas_analysis.sql        # ROAS, budget allocation
│   └── 05_accruals_governance.sql           # Month-end close, stale detection
│
├── python/
│   ├── 01_variance_analysis.py       # Forecast accuracy, variance flags
│   ├── 02_partner_profitability.py   # Partner health scoring, GP waterfall
│   ├── 03_roas_incrementality.py     # OLS lift model, budget reallocation
│   ├── 04_accruals_automation.py     # Stale detection, close readiness
│   └── 05_executive_dashboard.py     # Single-page KPI executive view
│
├── dashboard/                        # All generated charts & CSVs
└── README.md
```

---

## Key Analytical Features

### 1. Partner Economics Engine (`sql/02`, `python/02`)
- GP waterfall: Revenue → COGS → Promo → Channel Fees → Gross Profit
- Partner health score (composite: GP margin 40%, promo efficiency 30%, ASP 30%)
- YoY partner performance with at-risk flagging
- Contract review triggers based on declining promo ROI

### 2. Variance Analysis & Forecasting (`sql/03`, `python/01`)
- Monthly budget vs actuals vs prior-month forecast
- MAPE-based forecast accuracy scoring per country
- Rolling 3-month average spend trends by device
- YTD budget pacing with utilisation rate
- Scenario modelling: ±10% revenue sensitivity analysis

### 3. ROAS & Incrementality (`sql/04`, `python/03`)
- Blended and campaign-level ROAS by country
- OLS regression model: marginal ROAS per $1 of spend
- Automated budget reallocation recommendations
- Heatmap: Campaign × Country performance matrix

### 4. Accruals & Governance (`sql/05`, `python/04`)
- Automated accrual classification (on-track / over / under)
- Stale accrual detection: 3-month rolling balance growth flag
- Month-end close readiness dashboard
- Controllership-ready governance reporting

### 5. Executive Dashboard (`python/05`)
- Single-page KPI tile layout (Revenue, GP%, ROAS, Forecast Accuracy)
- Revenue & GP trend with dual-axis overlay
- Country GP ranking + Device revenue mix

---

## How to Run

```bash
# Install dependencies
pip install pandas numpy matplotlib scikit-learn

# Generate synthetic data
python data/generate_data.py

# Run analysis modules
python python/01_variance_analysis.py
python python/02_partner_profitability.py
python python/03_roas_incrementality.py
python python/04_accruals_automation.py
python python/05_executive_dashboard.py

# SQL: compatible with PostgreSQL, BigQuery, DuckDB
# Load CSVs from data/ and run sql/ scripts in order
```

---

## Results Summary (24-Month Synthetic EMEA Dataset)

| Metric | Value |
|---|---|
| Total Revenue | $4.17B |
| GP Margin | 25.0% |
| Forecast Accuracy (avg) | 93.5% |
| Top ROAS Campaign | Trade-In (2327x marginal) |
| Stale Accruals Flagged | 48 items |
| Partner Health: Healthy | 100% of partners |

---

*All data is synthetically generated for portfolio demonstration purposes.*
