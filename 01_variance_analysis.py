"""
Variance Analysis & Financial Forecasting Engine
Google Devices & Services EMEA Finance

Demonstrates:
- Full-cycle variance analysis (budget vs actual vs prior forecast)
- MAPE-based forecast accuracy scoring
- Automated anomaly flagging
- Executive-ready output tables
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'dashboard')
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(DATA_DIR, 'budget_vs_actuals.csv'), parse_dates=['date'])

# --- 1. Monthly summary ---
monthly = (df.groupby(['date','country'])
             .agg(budget=('budget_usd','sum'),
                  actuals=('actuals_usd','sum'),
                  forecast_prev=('forecast_prev_month_usd','sum'))
             .reset_index())

monthly['var_vs_budget']    = monthly['actuals'] - monthly['budget']
monthly['var_pct']          = monthly['var_vs_budget'] / monthly['budget'] * 100
monthly['var_vs_forecast']  = monthly['actuals'] - monthly['forecast_prev']
monthly['flag'] = monthly['var_pct'].abs().apply(
    lambda x: 'NEEDS_REVIEW' if x > 10 else ('MONITOR' if x > 5 else 'ON_TRACK'))

# --- 2. Forecast Accuracy (MAPE) ---
accuracy = (monthly.groupby('country')
                   .apply(lambda g: pd.Series({
                       'MAPE_vs_budget':   g['var_pct'].abs().mean(),
                       'MAPE_vs_forecast': (g['var_vs_forecast'].abs() / g['actuals'] * 100).mean(),
                       'total_actuals':    g['actuals'].sum()
                   }))
                   .reset_index())
accuracy['accuracy_score'] = 100 - accuracy['MAPE_vs_budget']
accuracy = accuracy.sort_values('accuracy_score', ascending=False)
accuracy['rank'] = range(1, len(accuracy)+1)

print("=== TOP 5 FORECAST ACCURACY COUNTRIES ===")
print(accuracy[['rank','country','accuracy_score','MAPE_vs_budget']].head())

# --- 3. Variance waterfall chart (top-10 countries, 2024) ---
df24 = monthly[monthly['date'].dt.year == 2024]
country_var = (df24.groupby('country')
                   .agg(budget=('budget','sum'), actuals=('actuals','sum'))
                   .reset_index())
country_var['variance'] = country_var['actuals'] - country_var['budget']
country_var = country_var.sort_values('variance')

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.patch.set_facecolor('#0f1117')
colors_bar = ['#ef4444' if v < 0 else '#22c55e' for v in country_var['variance']]
axes[0].set_facecolor('#0f1117')
bars = axes[0].barh(country_var['country'], country_var['variance']/1e6, color=colors_bar, height=0.6)
axes[0].axvline(0, color='white', linewidth=0.8, alpha=0.5)
axes[0].set_xlabel('Variance (USD M)', color='white')
axes[0].set_title('Budget Variance by Country — 2024', color='white', fontsize=11, pad=12)
axes[0].tick_params(colors='white')
for spine in axes[0].spines.values(): spine.set_color('#333')

# Monthly trend: UK actuals vs budget
uk = monthly[monthly['country']=='UK'].sort_values('date')
axes[1].set_facecolor('#0f1117')
axes[1].plot(uk['date'], uk['budget']/1e6,    '--', color='#94a3b8', label='Budget',   linewidth=1.5)
axes[1].plot(uk['date'], uk['actuals']/1e6,         color='#38bdf8', label='Actuals',  linewidth=2)
axes[1].plot(uk['date'], uk['forecast_prev']/1e6, ':', color='#fb923c', label='Prior Fcst', linewidth=1.5)
axes[1].set_title('UK: Budget vs Actuals vs Forecast', color='white', fontsize=11, pad=12)
axes[1].set_xlabel('Month', color='white')
axes[1].set_ylabel('USD M', color='white')
axes[1].legend(facecolor='#1e293b', labelcolor='white', fontsize=8)
axes[1].tick_params(colors='white')
for spine in axes[1].spines.values(): spine.set_color('#333')
plt.xticks(rotation=30, ha='right')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'variance_analysis.png'), dpi=150, bbox_inches='tight', facecolor='#0f1117')
plt.close()
print("Chart saved: variance_analysis.png")

# Save outputs
monthly.to_csv(os.path.join(OUT_DIR, 'variance_summary.csv'), index=False)
accuracy.to_csv(os.path.join(OUT_DIR, 'forecast_accuracy.csv'), index=False)
print("Outputs saved.")
