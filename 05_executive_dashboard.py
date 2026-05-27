"""
Executive KPI Dashboard Builder
Google Devices & Services EMEA Finance

Builds a single-page executive summary with all key metrics:
- Revenue, GP, ROAS, Forecast Accuracy, Accrual Health
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'dashboard')

pe  = pd.read_csv(os.path.join(DATA_DIR, 'partner_economics.csv'),   parse_dates=['date'])
cp  = pd.read_csv(os.path.join(DATA_DIR, 'campaign_performance.csv'),parse_dates=['date'])
bva = pd.read_csv(os.path.join(DATA_DIR, 'budget_vs_actuals.csv'),   parse_dates=['date'])
ac  = pd.read_csv(os.path.join(DATA_DIR, 'accruals.csv'),            parse_dates=['date'])

# Aggregate KPIs
total_rev   = pe['gross_revenue_usd'].sum() / 1e6
total_gp    = pe['gross_profit_usd'].sum() / 1e6
gp_margin   = total_gp / total_rev * 100
blended_roas= cp['revenue_driven_usd'].sum() / cp['spend_usd'].sum()
fcst_acc    = 100 - bva['variance_to_budget_pct'].abs().mean()
on_track_pct= (ac['status']=='On_track').sum() / len(ac) * 100

# Monthly revenue trend
monthly_rev = pe.groupby('date')['gross_revenue_usd'].sum().reset_index()
monthly_gp  = pe.groupby('date')['gross_profit_usd'].sum().reset_index()
monthly_roas= cp.groupby('date').apply(lambda g: g['revenue_driven_usd'].sum()/g['spend_usd'].sum()).reset_index(name='roas')
country_gp  = pe.groupby('country')['gross_profit_usd'].sum().sort_values(ascending=False).head(8)
device_rev  = pe.groupby('device')['gross_revenue_usd'].sum().sort_values(ascending=False)

fig = plt.figure(figsize=(18, 12), facecolor='#0a0e1a')
gs = gridspec.GridSpec(3, 4, figure=fig, hspace=0.5, wspace=0.35)

TITLE_COLOR = '#e2e8f0'
LABEL_COLOR = '#94a3b8'
BG = '#111827'
ACCENT = '#38bdf8'
GREEN  = '#22c55e'
ORANGE = '#f59e0b'
RED    = '#ef4444'

def kpi_box(ax, value, label, color=ACCENT, prefix='', suffix=''):
    ax.set_facecolor(BG)
    ax.set_xlim(0,1); ax.set_ylim(0,1)
    ax.axis('off')
    ax.text(0.5, 0.65, f'{prefix}{value:.1f}{suffix}', ha='center', va='center',
            fontsize=22, fontweight='bold', color=color,
            transform=ax.transAxes)
    ax.text(0.5, 0.25, label, ha='center', va='center',
            fontsize=9, color=LABEL_COLOR, transform=ax.transAxes)
    for spine in ax.spines.values(): spine.set_color('#1e293b')
    ax.set_facecolor('#131d2e')

# Row 0: KPI tiles
ax0 = fig.add_subplot(gs[0,0]); kpi_box(ax0, total_rev,   'Total Revenue (USD M)', ACCENT, '$')
ax1 = fig.add_subplot(gs[0,1]); kpi_box(ax1, gp_margin,   'GP Margin %', GREEN, suffix='%')
ax2 = fig.add_subplot(gs[0,2]); kpi_box(ax2, blended_roas,'Blended ROAS', ORANGE, suffix='x')
ax3 = fig.add_subplot(gs[0,3]); kpi_box(ax3, fcst_acc,    'Forecast Accuracy %', '#a78bfa', suffix='%')

# Row 1: Revenue & GP trend
ax4 = fig.add_subplot(gs[1, :2])
ax4.set_facecolor(BG)
ax4.plot(monthly_rev['date'], monthly_rev['gross_revenue_usd']/1e6, color=ACCENT, lw=2, label='Revenue')
ax4.fill_between(monthly_rev['date'], monthly_rev['gross_revenue_usd']/1e6, alpha=0.1, color=ACCENT)
ax4b = ax4.twinx()
ax4b.plot(monthly_gp['date'], monthly_gp['gross_profit_usd']/1e6, color=GREEN, lw=1.8, linestyle='--', label='GP')
ax4.set_title('Monthly Revenue & Gross Profit (USD M)', color=TITLE_COLOR, fontsize=10)
ax4.set_ylabel('Revenue (USD M)', color=LABEL_COLOR, fontsize=8)
ax4b.set_ylabel('GP (USD M)', color=LABEL_COLOR, fontsize=8)
ax4.tick_params(colors=LABEL_COLOR, labelsize=7)
ax4b.tick_params(colors=LABEL_COLOR, labelsize=7)
lines1, labs1 = ax4.get_legend_handles_labels()
lines2, labs2 = ax4b.get_legend_handles_labels()
ax4.legend(lines1+lines2, labs1+labs2, facecolor='#1e293b', labelcolor='white', fontsize=7, loc='upper left')
for spine in ax4.spines.values(): spine.set_color('#333')

# ROAS trend
ax5 = fig.add_subplot(gs[1, 2:])
ax5.set_facecolor(BG)
ax5.plot(monthly_roas['date'], monthly_roas['roas'], color=ORANGE, lw=2)
ax5.axhline(monthly_roas['roas'].mean(), color='white', lw=0.8, linestyle='--', alpha=0.5)
ax5.fill_between(monthly_roas['date'], monthly_roas['roas'], alpha=0.1, color=ORANGE)
ax5.set_title('Monthly Blended ROAS', color=TITLE_COLOR, fontsize=10)
ax5.set_ylabel('ROAS (x)', color=LABEL_COLOR, fontsize=8)
ax5.tick_params(colors=LABEL_COLOR, labelsize=7)
for spine in ax5.spines.values(): spine.set_color('#333')

# Row 2: Country GP + Device mix
ax6 = fig.add_subplot(gs[2, :2])
ax6.set_facecolor(BG)
bar_colors = [ACCENT if i < 3 else '#334155' for i in range(len(country_gp))]
ax6.barh(country_gp.index[::-1], country_gp.values[::-1]/1e6, color=bar_colors[::-1], height=0.6)
ax6.set_title('Gross Profit by Country (USD M)', color=TITLE_COLOR, fontsize=10)
ax6.set_xlabel('USD M', color=LABEL_COLOR, fontsize=8)
ax6.tick_params(colors=LABEL_COLOR, labelsize=8)
for spine in ax6.spines.values(): spine.set_color('#333')

ax7 = fig.add_subplot(gs[2, 2:])
ax7.set_facecolor('#131d2e')
colors_dev = [ACCENT, GREEN, ORANGE, '#a78bfa', RED, '#fb7185']
wedges, texts, autotexts = ax7.pie(device_rev.values, labels=[d.replace('_',' ') for d in device_rev.index],
                                    autopct='%1.0f%%', colors=colors_dev, startangle=90,
                                    textprops={'color':'white','fontsize':8})
for at in autotexts: at.set_fontsize(7)
ax7.set_title('Revenue Mix by Device', color=TITLE_COLOR, fontsize=10)

# Title
fig.text(0.5, 0.98, 'Google Devices & Services — EMEA Finance KPI Dashboard',
         ha='center', va='top', fontsize=15, fontweight='bold', color=TITLE_COLOR)
fig.text(0.5, 0.955, '24-Month Rolling View  |  All Markets  |  Built with Python + SQL',
         ha='center', va='top', fontsize=9, color=LABEL_COLOR)

plt.savefig(os.path.join(OUT_DIR, 'executive_dashboard.png'), dpi=150,
            bbox_inches='tight', facecolor='#0a0e1a')
plt.close()
print(f"Executive dashboard saved.")
print(f"\nKPI Summary:")
print(f"  Total Revenue : ${total_rev:,.1f}M")
print(f"  GP Margin     : {gp_margin:.1f}%")
print(f"  Blended ROAS  : {blended_roas:.2f}x")
print(f"  Forecast Acc  : {fcst_acc:.1f}%")
print(f"  Accrual OnTrk : {on_track_pct:.1f}%")
