import os
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE_DIR, "output")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "website_traffic.csv"))
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")

print("=== DATA QUALITY ===")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("\\nMissing values:\\n", df.isnull().sum())
print("\\nDuplicate rows:", df.duplicated().sum())

df = df.drop_duplicates().copy()
num_cols = ["Users","Sessions","Bounce_Rate","Conversions","Revenue"]
df[num_cols] = df[num_cols].fillna(0)
df["Conversion_Rate"] = (df["Conversions"] / df["Sessions"].replace(0,1) * 100).round(2)
df["Month"] = df["Date"].dt.to_period("M").astype(str)

summary = df.groupby("Traffic_Source").agg(
    Users=("Users","sum"),
    Sessions=("Sessions","sum"),
    Conversions=("Conversions","sum"),
    Revenue=("Revenue","sum"),
    Avg_Bounce_Rate=("Bounce_Rate","mean")
).reset_index()

summary["Conversion_Rate"] = (summary["Conversions"]/summary["Sessions"]*100).round(2)
summary["Revenue"] = summary["Revenue"].round(2)
summary["Avg_Bounce_Rate"] = summary["Avg_Bounce_Rate"].round(2)
summary.to_csv(os.path.join(OUT,"traffic_source_summary.csv"),index=False)

monthly = df.groupby("Month").agg(
    Sessions=("Sessions","sum"), Users=("Users","sum"),
    Conversions=("Conversions","sum"), Revenue=("Revenue","sum")
).reset_index()
monthly.to_csv(os.path.join(OUT,"monthly_summary.csv"),index=False)

# 1 Sessions by source
d=summary.sort_values("Sessions",ascending=False)
plt.figure(figsize=(10,6))
plt.bar(d["Traffic_Source"],d["Sessions"])
plt.title("Website Sessions by Traffic Source")
plt.xlabel("Traffic Source"); plt.ylabel("Total Sessions")
plt.xticks(rotation=30,ha="right"); plt.tight_layout()
plt.savefig(os.path.join(OUT,"01_sessions_by_source.png"),dpi=200); plt.close()

# 2 Conversion rate
d=summary.sort_values("Conversion_Rate",ascending=False)
plt.figure(figsize=(10,6))
plt.bar(d["Traffic_Source"],d["Conversion_Rate"])
plt.title("Conversion Rate by Traffic Source")
plt.xlabel("Traffic Source"); plt.ylabel("Conversion Rate (%)")
plt.xticks(rotation=30,ha="right"); plt.tight_layout()
plt.savefig(os.path.join(OUT,"02_conversion_rate_by_source.png"),dpi=200); plt.close()

# 3 Bounce rate
d=summary.sort_values("Avg_Bounce_Rate",ascending=False)
plt.figure(figsize=(10,6))
plt.bar(d["Traffic_Source"],d["Avg_Bounce_Rate"])
plt.title("Average Bounce Rate by Traffic Source")
plt.xlabel("Traffic Source"); plt.ylabel("Bounce Rate (%)")
plt.xticks(rotation=30,ha="right"); plt.tight_layout()
plt.savefig(os.path.join(OUT,"03_bounce_rate_by_source.png"),dpi=200); plt.close()

# 4 Monthly sessions
plt.figure(figsize=(10,6))
plt.plot(monthly["Month"],monthly["Sessions"],marker="o")
plt.title("Monthly Website Sessions Trend")
plt.xlabel("Month"); plt.ylabel("Sessions")
plt.xticks(rotation=45,ha="right"); plt.tight_layout()
plt.savefig(os.path.join(OUT,"04_monthly_sessions_trend.png"),dpi=200); plt.close()

# 5 Traffic share
d=summary.sort_values("Sessions",ascending=False)
plt.figure(figsize=(8,8))
plt.pie(d["Sessions"],labels=d["Traffic_Source"],autopct="%1.1f%%",startangle=90)
plt.title("Traffic Share by Source"); plt.tight_layout()
plt.savefig(os.path.join(OUT,"05_traffic_share_pie.png"),dpi=200); plt.close()

# 6 Revenue
d=summary.sort_values("Revenue",ascending=False)
plt.figure(figsize=(10,6))
plt.bar(d["Traffic_Source"],d["Revenue"])
plt.title("Revenue by Traffic Source")
plt.xlabel("Traffic Source"); plt.ylabel("Revenue")
plt.xticks(rotation=30,ha="right"); plt.tight_layout()
plt.savefig(os.path.join(OUT,"06_revenue_by_source.png"),dpi=200); plt.close()

ht=summary.loc[summary["Sessions"].idxmax()]
bc=summary.loc[summary["Conversion_Rate"].idxmax()]
hb=summary.loc[summary["Avg_Bounce_Rate"].idxmax()]
hr=summary.loc[summary["Revenue"].idxmax()]

insights=f"""WEBSITE TRAFFIC SOURCES - KEY INSIGHTS

1. Highest Traffic:
   {ht["Traffic_Source"]} generated {int(ht["Sessions"])} sessions.

2. Best Conversion Rate:
   {bc["Traffic_Source"]} achieved {bc["Conversion_Rate"]:.2f}% conversion rate.

3. Highest Bounce Rate:
   {hb["Traffic_Source"]} had an average bounce rate of {hb["Avg_Bounce_Rate"]:.2f}%.

4. Highest Revenue:
   {hr["Traffic_Source"]} generated {hr["Revenue"]:.2f} revenue.

5. Business Recommendation:
   Focus investment on channels that combine high traffic with strong conversion
   and revenue. Improve landing pages and audience targeting for high-bounce
   channels. Evaluate marketing performance using conversions and revenue,
   not traffic volume alone.
"""
with open(os.path.join(OUT,"key_insights.txt"),"w",encoding="utf-8") as f:
    f.write(insights)

print("\\n=== TRAFFIC SOURCE SUMMARY ===")
print(summary.to_string(index=False))
print("\\nAnalysis completed successfully. Check the output folder.")
