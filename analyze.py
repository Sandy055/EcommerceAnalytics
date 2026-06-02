import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import os

# --- Load CSVs ---
customers = pd.read_csv("data/customers.csv")
products = pd.read_csv("data/products.csv")
transactions = pd.read_csv("data/transactions.csv")
transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"])

print(f"✅ Data loaded: {len(transactions):,} transactions, {len(customers):,} customers")

# --- Load into SQLite ---
conn = sqlite3.connect("data/ecommerce.db")
customers.to_sql("customers", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)
transactions.to_sql("transactions", conn, if_exists="replace", index=False)
print("✅ Data loaded into SQLite database")

# --- SQL Queries ---

# 1. Revenue by category
revenue_by_category = pd.read_sql_query("""
    SELECT 
        p.category,
        COUNT(t.transaction_id) AS total_transactions,
        SUM(t.quantity) AS total_units_sold,
        ROUND(SUM(t.total_amount), 2) AS total_revenue,
        ROUND(AVG(t.total_amount), 2) AS avg_order_value
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    GROUP BY p.category
    ORDER BY total_revenue DESC
""", conn)

# 2. RFM Scoring
latest_date = transactions["transaction_date"].max()
rfm_raw = pd.read_sql_query("""
    SELECT 
        c.customer_id,
        c.segment,
        c.region,
        MAX(t.transaction_date) AS last_purchase_date,
        COUNT(t.transaction_id) AS frequency,
        ROUND(SUM(t.total_amount), 2) AS monetary
    FROM customers c
    JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.segment, c.region
""", conn)

rfm_raw["last_purchase_date"] = pd.to_datetime(rfm_raw["last_purchase_date"])
rfm_raw["recency"] = (latest_date - rfm_raw["last_purchase_date"]).dt.days

# Score each dimension 1-5
rfm_raw["R_score"] = pd.qcut(rfm_raw["recency"], q=5, labels=[5,4,3,2,1]).astype(int)
rfm_raw["F_score"] = pd.qcut(rfm_raw["frequency"].rank(method="first"), q=5, labels=[1,2,3,4,5]).astype(int)
rfm_raw["M_score"] = pd.qcut(rfm_raw["monetary"].rank(method="first"), q=5, labels=[1,2,3,4,5]).astype(int)
rfm_raw["RFM_score"] = rfm_raw["R_score"] + rfm_raw["F_score"] + rfm_raw["M_score"]

# Segment customers by RFM
def rfm_segment(score):
    if score >= 13:
        return "Champions"
    elif score >= 10:
        return "Loyal Customers"
    elif score >= 7:
        return "At Risk"
    else:
        return "Lost"

rfm_raw["rfm_segment"] = rfm_raw["RFM_score"].apply(rfm_segment)

# 3. Churn by segment
churn_by_segment = pd.read_sql_query("""
    SELECT 
        segment,
        COUNT(customer_id) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(100.0 * SUM(churned) / COUNT(customer_id), 2) AS churn_rate_pct,
        ROUND(AVG(lifetime_value), 2) AS avg_lifetime_value
    FROM customers
    GROUP BY segment
    ORDER BY churn_rate_pct DESC
""", conn)

# 4. CLV by segment
clv_by_segment = pd.read_sql_query("""
    SELECT 
        segment,
        COUNT(customer_id) AS total_customers,
        ROUND(AVG(lifetime_value), 2) AS avg_clv,
        ROUND(MIN(lifetime_value), 2) AS min_clv,
        ROUND(MAX(lifetime_value), 2) AS max_clv
    FROM customers
    GROUP BY segment
    ORDER BY avg_clv DESC
""", conn)

# 5. Monthly revenue
monthly_revenue = pd.read_sql_query("""
    SELECT 
        strftime('%Y-%m', transaction_date) AS month,
        COUNT(transaction_id) AS total_transactions,
        COUNT(DISTINCT customer_id) AS unique_customers,
        ROUND(SUM(total_amount), 2) AS monthly_revenue,
        ROUND(AVG(total_amount), 2) AS avg_order_value
    FROM transactions
    GROUP BY month
    ORDER BY month ASC
""", conn)

# 6. Cohort retention
transactions["signup_date"] = transactions["customer_id"].map(
    customers.set_index("customer_id")["signup_date"]
)
transactions["signup_date"] = pd.to_datetime(transactions["signup_date"])
transactions["cohort_month"] = transactions["signup_date"].dt.to_period("M")
transactions["transaction_month"] = transactions["transaction_date"].dt.to_period("M")
transactions["months_since_signup"] = (
    transactions["transaction_month"] - transactions["cohort_month"]
).apply(lambda x: x.n)

cohort = transactions[transactions["months_since_signup"] >= 0].groupby(
    ["cohort_month", "months_since_signup"]
)["customer_id"].nunique().reset_index()
cohort.columns = ["cohort_month", "months_since_signup", "customers"]
cohort_pivot = cohort.pivot(index="cohort_month", columns="months_since_signup", values="customers")
cohort_size = cohort_pivot[0]
cohort_retention = cohort_pivot.divide(cohort_size, axis=0).round(3) * 100

conn.close()
print("✅ SQL queries and RFM scoring complete")

# --- Save outputs ---
os.makedirs("outputs", exist_ok=True)
revenue_by_category.to_csv("outputs/revenue_by_category.csv", index=False)
rfm_raw.to_csv("outputs/rfm_scores.csv", index=False)
churn_by_segment.to_csv("outputs/churn_by_segment.csv", index=False)
clv_by_segment.to_csv("outputs/clv_by_segment.csv", index=False)
monthly_revenue.to_csv("outputs/monthly_revenue.csv", index=False)
print("✅ Query results saved to outputs/")

# --- Excel export for ad hoc ---
with pd.ExcelWriter("outputs/ecommerce_analytics_report.xlsx", engine="openpyxl") as writer:
    revenue_by_category.to_excel(writer, sheet_name="Revenue by Category", index=False)
    rfm_raw.to_excel(writer, sheet_name="RFM Scores", index=False)
    churn_by_segment.to_excel(writer, sheet_name="Churn by Segment", index=False)
    clv_by_segment.to_excel(writer, sheet_name="CLV by Segment", index=False)
    monthly_revenue.to_excel(writer, sheet_name="Monthly Revenue", index=False)
print("✅ Excel report saved to outputs/ecommerce_analytics_report.xlsx")

# --- Charts ---
sns.set_theme(style="whitegrid")
os.makedirs("outputs/charts", exist_ok=True)

# Chart 1: Revenue by Category
plt.figure(figsize=(10, 6))
sns.barplot(data=revenue_by_category, x="total_revenue", y="category", color="steelblue")
plt.title("Total Revenue by Product Category", fontsize=14, fontweight="bold")
plt.xlabel("Total Revenue ($)")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig("outputs/charts/revenue_by_category.png")
plt.close()

# Chart 2: RFM Segment Distribution
rfm_dist = rfm_raw["rfm_segment"].value_counts().reset_index()
rfm_dist.columns = ["segment", "count"]
plt.figure(figsize=(8, 5))
sns.barplot(data=rfm_dist, x="segment", y="count", palette="Set2")
plt.title("Customer RFM Segment Distribution", fontsize=14, fontweight="bold")
plt.xlabel("RFM Segment")
plt.ylabel("Number of Customers")
plt.tight_layout()
plt.savefig("outputs/charts/rfm_segments.png")
plt.close()

# Chart 3: Churn Rate by Segment
plt.figure(figsize=(8, 5))
sns.barplot(data=churn_by_segment, x="segment", y="churn_rate_pct", palette="Reds_d")
plt.title("Churn Rate by Customer Segment (%)", fontsize=14, fontweight="bold")
plt.xlabel("Segment")
plt.ylabel("Churn Rate (%)")
plt.tight_layout()
plt.savefig("outputs/charts/churn_by_segment.png")
plt.close()

# Chart 4: CLV by Segment
plt.figure(figsize=(8, 5))
sns.barplot(data=clv_by_segment, x="segment", y="avg_clv", palette="Blues_d")
plt.title("Average Customer Lifetime Value by Segment ($)", fontsize=14, fontweight="bold")
plt.xlabel("Segment")
plt.ylabel("Average CLV ($)")
plt.tight_layout()
plt.savefig("outputs/charts/clv_by_segment.png")
plt.close()

# Chart 5: Monthly Revenue Trend
plt.figure(figsize=(14, 5))
plt.plot(monthly_revenue["month"], monthly_revenue["monthly_revenue"],
         marker="o", color="steelblue", linewidth=2)
plt.title("Monthly Revenue Trend", fontsize=14, fontweight="bold")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("outputs/charts/monthly_revenue_trend.png")
plt.close()

# Chart 6: Cohort Retention Heatmap
plt.figure(figsize=(16, 8))
sns.heatmap(
    cohort_retention.iloc[:12, :12],
    annot=True, fmt=".0f",
    cmap="YlGnBu", linewidths=0.5
)
plt.title("Cohort Retention Rate (%) — First 12 Months", fontsize=14, fontweight="bold")
plt.xlabel("Months Since Signup")
plt.ylabel("Cohort Month")
plt.tight_layout()
plt.savefig("outputs/charts/cohort_retention.png")
plt.close()

print("✅ All charts saved to outputs/charts/")
print("\n📊 Summary Insights:")
print(f"   Total Transactions:     {len(transactions):,}")
print(f"   Overall Churn Rate:     {customers['churned'].mean():.1%}")
print(f"   Top Category:           {revenue_by_category.iloc[0]['category']} (${revenue_by_category.iloc[0]['total_revenue']:,})")
print(f"   Highest CLV Segment:    {clv_by_segment.iloc[0]['segment']} (${clv_by_segment.iloc[0]['avg_clv']:,})")
print(f"   RFM Champions:          {(rfm_raw['rfm_segment'] == 'Champions').sum()} customers")
print(f"   RFM Lost Customers:     {(rfm_raw['rfm_segment'] == 'Lost').sum()} customers")