"""
Accruals Management & Month-End Close Automation
Google Devices & Services EMEA Finance

Demonstrates:
- Automated accrual status classification
- Stale accrual detection (governance guardrail)
- Month-end close readiness report
- Executive summary table generation
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

df = pd.read_csv(os.path.join(DATA_DIR, 'accruals.csv'), parse_dates=['date'])

# --- 1. Month-End Close Readiness ---
close_summary = (df.groupby('date')
                   .agg(total_accrued=('accrued_usd','sum'),
                        total_released=('released_usd','sum'),
                        net_balance=('closing_balance_usd','sum'),
                        n_items=('accrual_type','count'),
                        on_track=('status', lambda x: (x=='On_track').sum()),
                        over=('status', lambda x: (x=='Over_accrued').sum()),
                        under=('status', lambda x: (x=='Under_accrued').sum()))
                   .reset_index())
close_summary['on_track_pct'] = close_summary['on_track'] / close_summary['n_items'] * 100
close_summary['risk_score']   = (close_summary['over'] + close_summary['under']) / close_summary['n_items'] * 100

# --- 2. Stale Accrual Detection ---
df_sorted = df.sort_values(['country','accrual_type','date'])
df_sorted['balance_3m_ago'] = (df_sorted.groupby(['country','accrual_type'])['closing_balance_usd']
                                         .shift(3))
df_sorted['stale_flag'] = (
    (df_sorted['closing_balance_usd'] > df_sorted['balance_3m_ago']) &
    (df_sorted['closing_balance_usd'] > 5000)
)
stale = df_sorted[df_sorted['stale_flag']].copy()
stale['balance_growth'] = stale['closing_balance_usd'] - stale['balance_3m_ago']

print(f"=== STALE ACCRUALS DETECTED: {len(stale)} items requiring review ===")
print(stale[['date','country','accrual_type','closing_balance_usd','balance_growth']].head(10).to_string(index=False))

# --- 3. Visualisation ---
fig, axes = plt.subplots(2, 2, figsize=(14, 9))
fig.patch.set_facecolor('#0f1117')
fig.suptitle('Accruals Management Dashboard — EMEA', color='white', fontsize=14, y=1.01)

# (a) On-track % trend
ax = axes[0,0]
ax.set_facecolor('#0f1117')
ax.plot(close_summary['date'], close_summary['on_track_pct'], color='#22c55e', linewidth=2)
ax.fill_between(close_summary['date'], close_summary['on_track_pct'], alpha=0.15, color='#22c55e')
ax.axhline(80, color='#f59e0b', linestyle='--', linewidth=0.8, label='80% target')
ax.set_title('On-Track Accruals %', color='white')
ax.set_ylabel('%', color='white')
ax.legend(facecolor='#1e293b', labelcolor='white', fontsize=8)
ax.tick_params(colors='white')
for spine in ax.spines.values(): spine.set_color('#333')

# (b) Net balance trend
ax = axes[0,1]
ax.set_facecolor('#0f1117')
ax.bar(close_summary['date'], close_summary['net_balance']/1e3,
       color=['#ef4444' if v < 0 else '#38bdf8' for v in close_summary['net_balance']], width=20)
ax.axhline(0, color='white', linewidth=0.5)
ax.set_title('Net Accruals Balance (K USD)', color='white')
ax.set_ylabel('K USD', color='white')
ax.tick_params(colors='white')
for spine in ax.spines.values(): spine.set_color('#333')

# (c) Status breakdown (latest month)
latest = df[df['date']==df['date'].max()]
status_counts = latest['status'].value_counts()
ax = axes[1,0]
ax.set_facecolor('#0f1117')
colors_pie = ['#22c55e','#ef4444','#f59e0b'][:len(status_counts)]
wedges, texts, autotexts = ax.pie(status_counts.values, labels=status_counts.index,
                                   autopct='%1.0f%%', colors=colors_pie, startangle=90)
for t in texts+autotexts: t.set_color('white')
ax.set_title(f'Accrual Status — {df["date"].max().strftime("%b %Y")}', color='white')

# (d) Stale accruals by country
stale_by_country = stale.groupby('country')['balance_growth'].sum().sort_values()
ax = axes[1,1]
ax.set_facecolor('#0f1117')
ax.barh(stale_by_country.index, stale_by_country.values/1e3, color='#f87171', height=0.6)
ax.set_title('Stale Accrual Growth by Country (K USD)', color='white')
ax.set_xlabel('K USD — 3-month growth', color='white')
ax.tick_params(colors='white')
for spine in ax.spines.values(): spine.set_color('#333')

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'accruals_dashboard.png'), dpi=150, bbox_inches='tight', facecolor='#0f1117')
plt.close()

close_summary.to_csv(os.path.join(OUT_DIR, 'close_readiness.csv'), index=False)
stale[['date','country','accrual_type','closing_balance_usd','balance_growth']]\
    .to_csv(os.path.join(OUT_DIR, 'stale_accruals.csv'), index=False)
print("Accruals dashboard saved.")
