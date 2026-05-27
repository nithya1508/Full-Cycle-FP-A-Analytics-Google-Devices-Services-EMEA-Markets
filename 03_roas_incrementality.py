"""
ROAS & Incrementality Analysis Engine
Google Devices & Services EMEA Finance

Demonstrates:
- Blended & campaign-level ROAS calculation
- Incrementality estimation via regression-based lift model
- Budget reallocation recommendations
- Spend efficiency trending
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import os, warnings
warnings.filterwarnings('ignore')

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

df = pd.read_csv(os.path.join(DATA_DIR, 'campaign_performance.csv'), parse_dates=['date'])

# --- 1. ROAS Summary ---
roas_summary = (df.groupby(['campaign_type','country'])
                  .agg(spend=('spend_usd','sum'),
                       revenue=('revenue_driven_usd','sum'),
                       conversions=('conversions','sum'))
                  .reset_index())
roas_summary['roas']       = roas_summary['revenue'] / roas_summary['spend']
roas_summary['cpa']        = roas_summary['spend']  / roas_summary['conversions'].replace(0, np.nan)
roas_summary['roas_tier']  = pd.cut(roas_summary['roas'],
                                    bins=[0,2,4,6,np.inf],
                                    labels=['Low(<2x)','Mid(2-4x)','High(4-6x)','Elite(>6x)'])

# --- 2. Incrementality Lift Model (OLS spend → revenue) ---
incremental = []
for campaign in df['campaign_type'].unique():
    sub = df[df['campaign_type']==campaign].copy()
    X = sub[['spend_usd']].values
    y = sub['revenue_driven_usd'].values
    reg = LinearRegression().fit(X, y)
    incremental.append({
        'campaign_type':   campaign,
        'marginal_roas':   round(reg.coef_[0], 3),
        'r_squared':       round(reg.score(X, y), 3),
        'total_spend':     round(sub['spend_usd'].sum(), 0),
        'total_revenue':   round(sub['revenue_driven_usd'].sum(), 0)
    })
inc_df = pd.DataFrame(incremental).sort_values('marginal_roas', ascending=False)

print("=== INCREMENTAL ROAS BY CAMPAIGN ===")
print(inc_df.to_string(index=False))

# --- 3. Budget Reallocation Model ---
# Allocate proportionally to marginal ROAS
total_budget = inc_df['total_spend'].sum()
inc_df['optimal_share']       = inc_df['marginal_roas'] / inc_df['marginal_roas'].sum()
inc_df['optimal_spend']       = (inc_df['optimal_share'] * total_budget).round(0)
inc_df['current_share']       = inc_df['total_spend'] / total_budget
inc_df['reallocation_signal'] = (inc_df['optimal_share'] - inc_df['current_share']).apply(
    lambda x: 'INCREASE ▲' if x > 0.02 else ('DECREASE ▼' if x < -0.02 else 'HOLD —'))

print("\n=== BUDGET REALLOCATION RECOMMENDATIONS ===")
print(inc_df[['campaign_type','marginal_roas','current_share','optimal_share','reallocation_signal']].to_string(index=False))

# --- 4. ROAS Heatmap: Campaign x Country ---
roas_pivot = roas_summary.pivot_table(index='campaign_type', columns='country', values='roas', aggfunc='mean')

fig, axes = plt.subplots(1, 2, figsize=(15, 5))
fig.patch.set_facecolor('#0f1117')

# Heatmap
im = axes[0].imshow(roas_pivot.values, cmap='RdYlGn', aspect='auto', vmin=1, vmax=10)
axes[0].set_xticks(range(len(roas_pivot.columns)))
axes[0].set_yticks(range(len(roas_pivot.index)))
axes[0].set_xticklabels(roas_pivot.columns, rotation=45, ha='right', color='white', fontsize=8)
axes[0].set_yticklabels(roas_pivot.index, color='white', fontsize=8)
axes[0].set_title('ROAS Heatmap: Campaign × Country', color='white', fontsize=11, pad=10)
axes[0].set_facecolor('#0f1117')
for i in range(len(roas_pivot.index)):
    for j in range(len(roas_pivot.columns)):
        v = roas_pivot.values[i,j]
        if not np.isnan(v):
            axes[0].text(j, i, f'{v:.1f}', ha='center', va='center', fontsize=6,
                        color='black' if 3 < v < 7 else 'white')
plt.colorbar(im, ax=axes[0], shrink=0.8)

# Bar: Marginal ROAS
colors = ['#22c55e' if 'INCREASE' in r else '#ef4444' if 'DECREASE' in r else '#94a3b8'
          for r in inc_df['reallocation_signal']]
axes[1].set_facecolor('#0f1117')
axes[1].barh(inc_df['campaign_type'], inc_df['marginal_roas'], color=colors, height=0.6)
axes[1].set_xlabel('Marginal ROAS (OLS coefficient)', color='white')
axes[1].set_title('Incremental ROAS by Campaign\n(green=increase, red=decrease)', color='white', fontsize=11)
axes[1].tick_params(colors='white')
axes[1].axvline(inc_df['marginal_roas'].mean(), color='white', linestyle='--', linewidth=0.8, alpha=0.5, label='Avg')
axes[1].legend(facecolor='#1e293b', labelcolor='white', fontsize=8)
for spine in axes[1].spines.values(): spine.set_color('#333')

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'roas_analysis.png'), dpi=150, bbox_inches='tight', facecolor='#0f1117')
plt.close()

inc_df.to_csv(os.path.join(OUT_DIR, 'incremental_roas.csv'), index=False)
roas_summary.to_csv(os.path.join(OUT_DIR, 'roas_summary.csv'), index=False)
print("\nCharts & outputs saved.")
