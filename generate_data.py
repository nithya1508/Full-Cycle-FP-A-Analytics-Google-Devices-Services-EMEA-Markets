import pandas as pd
import numpy as np
import random
import os

np.random.seed(42)
random.seed(42)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

COUNTRIES = ["UK", "DE", "FR", "IT", "ES", "NL", "PL", "SE", "NO", "CH"]
PARTNERS = {
    "Carrier": ["Vodafone", "Deutsche_Telekom", "Orange", "Telefonica", "EE", "O2"],
    "Retail": ["MediaMarkt", "Currys", "Fnac-Darty", "Saturn", "Expert"]
}
DEVICES = ["Pixel_9", "Pixel_9_Pro", "Pixel_9_Pro_XL", "Pixel_Fold_2", "Pixel_Watch_3", "Pixel_Buds_Pro_2"]
CAMPAIGNS = ["Hero_Launch", "Always_On", "Carrier_Bundle", "Seasonal_Promo", "Trade_In", "B2B"]

dates = pd.date_range(start="2023-01-01", end="2024-12-31", freq="MS")

# Partner Economics
rows = []
for d in dates:
    for country in COUNTRIES:
        for ptype, plist in PARTNERS.items():
            for partner in random.sample(plist, k=random.randint(2, len(plist))):
                for device in random.sample(DEVICES, k=random.randint(2, 5)):
                    units = int(np.random.lognormal(mean=6.5, sigma=0.8))
                    asp = round(np.random.uniform(350, 1100), 2)
                    revenue = round(units * asp, 2)
                    cogs = round(revenue * np.random.uniform(0.55, 0.70), 2)
                    promo_spend = round(revenue * np.random.uniform(0.03, 0.12), 2)
                    channel_fee = round(revenue * np.random.uniform(0.02, 0.08), 2)
                    gross_profit = round(revenue - cogs - promo_spend - channel_fee, 2)
                    rows.append({"date": d.strftime("%Y-%m-%d"), "country": country,
                        "partner_type": ptype, "partner": partner, "device": device,
                        "units_sold": units, "asp_usd": asp, "gross_revenue_usd": revenue,
                        "cogs_usd": cogs, "promo_spend_usd": promo_spend, "channel_fee_usd": channel_fee,
                        "gross_profit_usd": gross_profit,
                        "gp_margin_pct": round(gross_profit / revenue * 100, 2) if revenue else 0})
pd.DataFrame(rows).to_csv(f"{OUTPUT_DIR}/partner_economics.csv", index=False)
print(f"partner_economics.csv: {len(rows)} rows")

# Campaign Performance
rows = []
for d in dates:
    for country in COUNTRIES:
        for campaign in CAMPAIGNS:
            spend = round(np.random.lognormal(mean=10.5, sigma=0.7), 2)
            impressions = int(spend * np.random.uniform(800, 2000))
            clicks = int(impressions * np.random.uniform(0.008, 0.035))
            conversions = int(clicks * np.random.uniform(0.02, 0.12))
            revenue_driven = round(conversions * np.random.uniform(400, 1000), 2)
            roas = round(revenue_driven / spend, 4) if spend else 0
            rows.append({"date": d.strftime("%Y-%m-%d"), "country": country,
                "campaign_type": campaign, "spend_usd": spend, "impressions": impressions,
                "clicks": clicks, "conversions": conversions, "revenue_driven_usd": revenue_driven,
                "roas": roas, "cpc_usd": round(spend / clicks, 4) if clicks else 0,
                "cvr_pct": round(conversions / clicks * 100, 4) if clicks else 0})
pd.DataFrame(rows).to_csv(f"{OUTPUT_DIR}/campaign_performance.csv", index=False)
print(f"campaign_performance.csv: {len(rows)} rows")

# Budget vs Actuals
rows = []
for d in dates:
    for country in COUNTRIES:
        for device in DEVICES:
            budget = round(np.random.lognormal(mean=13, sigma=0.5), 2)
            noise = np.random.normal(0, 0.08)
            actual = round(budget * (1 + noise), 2)
            forecast_prev = round(budget * (1 + np.random.normal(0, 0.04)), 2)
            variance = round(actual - budget, 2)
            rows.append({"date": d.strftime("%Y-%m-%d"), "country": country, "device": device,
                "budget_usd": budget, "forecast_prev_month_usd": forecast_prev,
                "actuals_usd": actual, "variance_to_budget_usd": variance,
                "variance_to_budget_pct": round(variance / budget * 100, 2) if budget else 0,
                "variance_to_forecast_usd": round(actual - forecast_prev, 2)})
pd.DataFrame(rows).to_csv(f"{OUTPUT_DIR}/budget_vs_actuals.csv", index=False)
print(f"budget_vs_actuals.csv: {len(rows)} rows")

# Accruals
rows = []
accrual_types = ["Marketing_Accrual", "Channel_Incentive", "Warranty_Reserve", "Co-op_Spend", "Trade-In_Subsidy"]
for d in dates:
    for country in random.sample(COUNTRIES, k=6):
        for atype in random.sample(accrual_types, k=random.randint(1, 4)):
            accrued = round(np.random.lognormal(mean=10, sigma=0.9), 2)
            released = round(accrued * np.random.uniform(0.7, 1.1), 2)
            balance = round(accrued - released, 2)
            rows.append({"date": d.strftime("%Y-%m-%d"), "country": country,
                "accrual_type": atype, "accrued_usd": accrued, "released_usd": released,
                "closing_balance_usd": balance,
                "status": "Over_accrued" if balance < 0 else ("Under_accrued" if balance > accrued * 0.2 else "On_track")})
pd.DataFrame(rows).to_csv(f"{OUTPUT_DIR}/accruals.csv", index=False)
print(f"accruals.csv: {len(rows)} rows")
print("Done!")
