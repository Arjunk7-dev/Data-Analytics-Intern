## InternID : CITS8330

## Multi-Channel Marketing Attribution

### Project Level
**Intermediate / Internship Submission Level**

This project analyzes a customer's marketing journey across multiple channels and determines how different channels contribute to conversions and revenue.

---

## Business Problem

A customer may interact with several marketing channels before purchasing. For example:

`Google Ads → Instagram → Email → Purchase`

Giving all conversion credit to only one channel can hide the real contribution of the other touchpoints.

This project compares three attribution approaches:

1. **First-Touch Attribution** — credit goes to the first touchpoint.
2. **Last-Touch Attribution** — credit goes to the final touchpoint.
3. **Linear Attribution** — credit is distributed equally across all touchpoints.

---

## Objectives

- Measure channel-level marketing performance.
- Calculate conversion rate, revenue, cost, ROAS and ROI.
- Compare multiple attribution models.
- Identify high-performing campaigns.
- Generate business-ready visualizations.
- Produce actionable marketing insights.

---

## Project Structure

```text
Multi_Channel_Marketing_Attribution_Internship/
│
├── data/
│   └── marketing_data.csv
│
├── src/
│   └── marketing_attribution.py
│
├── outputs/
│   ├── 01_revenue_by_channel.png
│   ├── 02_conversions_by_channel.png
│   ├── 03_roi_by_channel.png
│   ├── 04_attribution_model_comparison.png
│   ├── 05_top_campaigns.png
│   ├── channel_performance.csv
│   ├── attribution_models.csv
│   ├── campaign_performance.csv
│   └── executive_summary.txt
│
├── requirements.txt
└── README.md
```

---

## Dataset

The dataset contains customer marketing touchpoints with:

| Column | Meaning |
|---|---|
| Customer_ID | Unique customer |
| Date | Touchpoint date |
| Marketing_Channel | Source/channel |
| Campaign | Campaign name |
| Touchpoint | Journey sequence |
| Conversion | Conversion indicator |
| Revenue | Revenue generated |
| Cost | Marketing cost |

---

## KPIs

### Conversion Rate

`Conversions / Unique Customers × 100`

### ROAS

`Revenue / Marketing Cost`

### ROI

`(Revenue - Cost) / Marketing Cost × 100`

---

## Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- CSV data processing
- Data aggregation
- Marketing analytics

---

## How to Run

### Step 1 — Open terminal in the project folder

```bash
cd Multi_Channel_Marketing_Attribution_Internship
```

### Step 2 — Install libraries

```bash
pip install -r requirements.txt
```

### Step 3 — Run

```bash
python src/marketing_attribution.py
```

---

## Expected Output

The program generates:

- Channel performance report
- Campaign performance report
- Attribution model comparison
- Executive summary
- Revenue chart
- Conversion chart
- ROI chart
- Attribution comparison chart
- Top campaign chart

---

## Internship-Level Skills Demonstrated

- Data cleaning
- Data validation
- Exploratory data analysis
- KPI calculation
- Customer journey analysis
- Marketing attribution
- ROI and ROAS analysis
- Business insights
- Data visualization
- Report generation
- Professional project documentation

---

