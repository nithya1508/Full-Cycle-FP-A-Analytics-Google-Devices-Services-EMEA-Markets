"""
Partner Profitability & Retail/Carrier Economics Engine
Google Devices & Services EMEA Finance

Demonstrates:
- GP waterfall by partner type
- ASP, promo intensity, and channel fee analysis
- Partner health scoring (composite KPI)
- Risk-flagging for contract review
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

df = pd.read_csv(os.path.join(DATA_DIR, 'partner_economics.csv'), parse_dates=['date'])

# --- 1. Partner Profitability Scorecard ---
partner_score = (df.groupby(['partner','partner_type'])
                   .agg(
                       countries=('country','nunique'),
                       units=('units_sold','sum'),
                       revenue=('gross_revenue_usd','sum'),
                       cogs=('cogs_usd','sum'),
                       promo=('promo_spend_usd','sum'),
                       fees=('channel_fee_usd','sum'),
                       gp=('gross_profit_usd','sum')
                   ).reset_index())

partner_score['gp_margin']       = partner_score['gp'] / partner_score['revenue'] * 100
partner_score['promo_intensity'] = partner_score['promo'] / partner_score['revenue'] * 100
partner_score['avg_asp']         = partner_score['revenue'] / partner_score['units']

# Health score: weighted composite
partner_score['health_score'] = (
    0.4 * (partner_score['gp_margin'] / partner_score['gp_margin'].max() * 100) +
    0.3 * (1 - partner_score['promo_intensity'] / partner_score['promo_intensity'].max()) * 100 +
    0.3 * (partner_score['avg_asp'] / partner_score['avg_asp'].max() * 100)
).round(1)

partner_score['risk_flag'] = partner_score['health_score'].apply(
    lambda x: 'HIGH_RISK' if x < 40 else ('MONITOR' if x < 60 else 'HEALTHY'))

print("=== PARTNER HEALTH SCORECARD ===")
print(partner_score[['partner','partner_type','gp_margin','promo_intensity','health_score','risk_flag']]
      .sort_values('health_score').to_string(index=False))

# --- 2. GP Waterfall Chart ---
totals = partner_score.nlargest(8, 'revenue')
x = range(len(totals))
fig, ax = plt.subplots(figsize=(12, 5))
fig.patch.set_facecolor('#0f1117')
ax.set_facecolor('#0f1117')

width = 0.18
ax.bar([i - 1.5*width for i in x], totals['revenue']/1e6,     width, label='Revenue',  color='#38bdf8', alpha=0.9)
ax.bar([i - 0.5*width for i in x], totals['cogs']/1e6,        width, label='COGS',     color='#ef4444', alpha=0.9)
ax.bar([i + 0.5*width for i in x], totals['promo']/1e6,       width, label='Promo',    color='#f59e0b', alpha=0.9)
ax.bar([i + 1.5*width for i in x], totals['gp']/1e6,          width, label='GP',       color='#22c55e', alpha=0.9)

ax.set_xticks(list(x))
ax.set_xticklabels(totals['partner'], rotation=30, ha='right', color='white', fontsize=9)
ax.set_ylabel('USD Millions', color='white')
ax.set_title('Partner Economics Waterfall — Top 8 Partners', color='white', fontsize=12, pad=12)
ax.legend(facecolor='#1e293b', labelcolor='white')
ax.tick_params(colors='white')
for spine in ax.spines.values(): spine.set_color('#333')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'partner_profitability.png'), dpi=150, bbox_inches='tight', facecolor='#0f1117')
plt.close()

# --- 3. Promo Efficiency Scatter ---
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor('#0f1117')
ax.set_facecolor('#0f1117')
colors = {'Carrier':'#38bdf8','Retail':'#f59e0b'}
for ptype in partner_score['partner_type'].unique():
    sub = partner_score[partner_score['partner_type']==ptype]
    sc = ax.scatter(sub['promo_intensity'], sub['gp_margin'],
               s=sub['revenue']/sub['revenue'].max()*400+50,
               c=colors.get(ptype,'gray'), alpha=0.8, label=ptype)
for _, row in partner_score.iterrows():
    ax.annotate(row['partner'], (row['promo_intensity'], row['gp_margin']),
                fontsize=7, color='white', alpha=0.7, xytext=(4,4), textcoords='offset points')
ax.set_xlabel('Promo Intensity (%)', color='white')
ax.set_ylabel('GP Margin (%)', color='white')
ax.set_title('Promo Spend vs GP Margin (bubble = revenue)', color='white', fontsize=11)
ax.legend(facecolor='#1e293b', labelcolor='white')
ax.tick_params(colors='white')
for spine in ax.spines.values(): spine.set_color('#333')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'promo_efficiency.png'), dpi=150, bbox_inches='tight', facecolor='#0f1117')
plt.close()

partner_score.to_csv(os.path.join(OUT_DIR, 'partner_scorecard.csv'), index=False)
print("Charts & scorecard saved.")
