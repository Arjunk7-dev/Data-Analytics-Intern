

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "marketing_data.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# -----------------------------
# 1. Load and validate data
# -----------------------------
df = pd.read_csv(DATA_PATH)

required_columns = {
    "Customer_ID", "Date", "Marketing_Channel", "Campaign",
    "Touchpoint", "Conversion", "Revenue", "Cost"
}
missing = required_columns - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce").fillna(0)
df["Cost"] = pd.to_numeric(df["Cost"], errors="coerce").fillna(0)
df["Conversion"] = pd.to_numeric(df["Conversion"], errors="coerce").fillna(0).astype(int)

df = df.dropna(subset=["Customer_ID", "Date", "Marketing_Channel"])
df = df.drop_duplicates()

# -----------------------------
# 2. Customer-level conversion
# -----------------------------
customer_conversion = (
    df.groupby("Customer_ID")["Conversion"]
      .max()
      .rename("Converted")
)

df = df.merge(customer_conversion, on="Customer_ID", how="left")

# -----------------------------
# 3. Channel performance
# -----------------------------
channel = (
    df.groupby("Marketing_Channel")
      .agg(
          Touchpoints=("Customer_ID", "count"),
          Unique_Customers=("Customer_ID", "nunique"),
          Conversions=("Conversion", "sum"),
          Revenue=("Revenue", "sum"),
          Cost=("Cost", "sum")
      )
      .reset_index()
)

channel["Conversion_Rate_%"] = np.where(
    channel["Unique_Customers"] > 0,
    channel["Conversions"] / channel["Unique_Customers"] * 100,
    0
)

channel["ROAS"] = np.where(
    channel["Cost"] > 0,
    channel["Revenue"] / channel["Cost"],
    0
)

channel["ROI_%"] = np.where(
    channel["Cost"] > 0,
    (channel["Revenue"] - channel["Cost"]) / channel["Cost"] * 100,
    0
)

channel = channel.sort_values("Revenue", ascending=False)

# -----------------------------
# 4. Attribution models
# -----------------------------
journeys = df.sort_values(["Customer_ID", "Touchpoint"])
converted_ids = customer_conversion[customer_conversion == 1].index

converted_journeys = journeys[journeys["Customer_ID"].isin(converted_ids)]

# First touch
first_touch = converted_journeys.groupby("Customer_ID").first()
first_attr = first_touch["Marketing_Channel"].value_counts().rename("First_Touch")

# Last touch
last_touch = converted_journeys.groupby("Customer_ID").last()
last_attr = last_touch["Marketing_Channel"].value_counts().rename("Last_Touch")

# Linear attribution
linear_records = []
for customer_id, journey in converted_journeys.groupby("Customer_ID"):
    channels = journey["Marketing_Channel"].tolist()
    credit = 1 / len(channels)
    for channel_name in channels:
        linear_records.append({
            "Marketing_Channel": channel_name,
            "Linear": credit
        })

linear_attr = (
    pd.DataFrame(linear_records)
      .groupby("Marketing_Channel")["Linear"]
      .sum()
)

attribution = pd.concat(
    [first_attr, last_attr, linear_attr], axis=1
).fillna(0).reset_index()

for col in ["First_Touch", "Last_Touch", "Linear"]:
    attribution[col] = attribution[col].round(2)

attribution["Linear_Share_%"] = (
    attribution["Linear"] / attribution["Linear"].sum() * 100
).round(2)

# -----------------------------
# 5. Campaign performance
# -----------------------------
campaign = (
    df.groupby(["Marketing_Channel", "Campaign"])
      .agg(
          Touchpoints=("Customer_ID", "count"),
          Conversions=("Conversion", "sum"),
          Revenue=("Revenue", "sum"),
          Cost=("Cost", "sum")
      )
      .reset_index()
)

campaign["ROI_%"] = np.where(
    campaign["Cost"] > 0,
    (campaign["Revenue"] - campaign["Cost"]) / campaign["Cost"] * 100,
    0
)

campaign["ROAS"] = np.where(
    campaign["Cost"] > 0,
    campaign["Revenue"] / campaign["Cost"],
    0
)

campaign = campaign.sort_values("Revenue", ascending=False)

# -----------------------------
# 6. Executive KPIs
# -----------------------------
total_customers = df["Customer_ID"].nunique()
total_conversions = int(customer_conversion.sum())
total_revenue = df["Revenue"].sum()
total_cost = df["Cost"].sum()
conversion_rate = total_conversions / total_customers * 100
overall_roi = (total_revenue - total_cost) / total_cost * 100
overall_roas = total_revenue / total_cost

# -----------------------------
# 7. Save CSV reports
# -----------------------------
channel.to_csv(OUTPUT_DIR / "channel_performance.csv", index=False)
attribution.to_csv(OUTPUT_DIR / "attribution_models.csv", index=False)
campaign.to_csv(OUTPUT_DIR / "campaign_performance.csv", index=False)

# -----------------------------
# 8. Business insights
# -----------------------------
top_revenue = channel.iloc[0]
top_roi = channel.sort_values("ROI_%", ascending=False).iloc[0]
top_first = attribution.sort_values("First_Touch", ascending=False).iloc[0]
top_last = attribution.sort_values("Last_Touch", ascending=False).iloc[0]
top_linear = attribution.sort_values("Linear", ascending=False).iloc[0]

insights = f"""
MULTI-CHANNEL MARKETING ATTRIBUTION

=============================================

EXECUTIVE KPIs
---------------------------------------------
Total Customers       : {total_customers:,}
Total Conversions     : {total_conversions:,}
Conversion Rate       : {conversion_rate:.2f}%
Total Revenue         : ${total_revenue:,.2f}
Total Marketing Cost  : ${total_cost:,.2f}
Overall ROAS          : {overall_roas:.2f}x
Overall ROI           : {overall_roi:.2f}%

KEY BUSINESS INSIGHTS
---------------------------------------------
1. Highest revenue channel:
   {top_revenue['Marketing_Channel']} (${top_revenue['Revenue']:,.2f})

2. Highest ROI channel:
   {top_roi['Marketing_Channel']} ({top_roi['ROI_%']:.2f}%)

3. First-touch leader:
   {top_first['Marketing_Channel']} ({top_first['First_Touch']:.2f} attributed conversions)

4. Last-touch leader:
   {top_last['Marketing_Channel']} ({top_last['Last_Touch']:.2f} attributed conversions)

5. Linear attribution leader:
   {top_linear['Marketing_Channel']} ({top_linear['Linear']:.2f} attributed conversions)

RECOMMENDATION
---------------------------------------------
Use attribution models together rather than relying on one model.
First-touch is useful for acquisition analysis, last-touch is useful
for conversion/closing analysis, and linear attribution gives a more
balanced view of the complete customer journey.
"""

(OUTPUT_DIR / "executive_summary.txt").write_text(insights.strip(), encoding="utf-8")

# -----------------------------
# 9. Professional visualizations
# -----------------------------
def save_bar(x, y, title, xlabel, ylabel, filename, rotate=False):
    plt.figure(figsize=(10, 6))
    plt.bar(x, y)
    plt.title(title, fontsize=15, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    if rotate:
        plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=180)
    plt.close()

save_bar(
    channel["Marketing_Channel"], channel["Revenue"],
    "Revenue by Marketing Channel", "Marketing Channel",
    "Revenue ($)", "01_revenue_by_channel.png", True
)

save_bar(
    channel["Marketing_Channel"], channel["Conversions"],
    "Conversions by Marketing Channel", "Marketing Channel",
    "Conversions", "02_conversions_by_channel.png", True
)

save_bar(
    channel["Marketing_Channel"], channel["ROI_%"],
    "ROI by Marketing Channel", "Marketing Channel",
    "ROI (%)", "03_roi_by_channel.png", True
)

# Attribution comparison
plot_df = attribution.set_index("Marketing_Channel")[["First_Touch", "Last_Touch", "Linear"]]
plot_df.plot(kind="bar", figsize=(11, 6))
plt.title("Attribution Model Comparison", fontsize=15, fontweight="bold")
plt.xlabel("Marketing Channel")
plt.ylabel("Attributed Conversions")
plt.xticks(rotation=25, ha="right")
plt.legend(title="Model")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "04_attribution_model_comparison.png", dpi=180)
plt.close()

# Campaign revenue
top_campaigns = campaign.head(10).sort_values("Revenue")
plt.figure(figsize=(10, 6))
plt.barh(
    top_campaigns["Marketing_Channel"] + " - " + top_campaigns["Campaign"],
    top_campaigns["Revenue"]
)
plt.title("Top 10 Campaigns by Revenue", fontsize=15, fontweight="bold")
plt.xlabel("Revenue ($)")
plt.ylabel("Campaign")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "05_top_campaigns.png", dpi=180)
plt.close()

print("TASK 3 COMPLETED SUCCESSFULLY")
print("=" * 45)
print(f"Customers       : {total_customers:,}")
print(f"Conversions     : {total_conversions:,}")
print(f"Conversion Rate : {conversion_rate:.2f}%")
print(f"Revenue         : ${total_revenue:,.2f}")
print(f"Marketing Cost  : ${total_cost:,.2f}")
print(f"ROAS            : {overall_roas:.2f}x")
print(f"ROI             : {overall_roi:.2f}%")
print("\nReports saved in outputs/")
