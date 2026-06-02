# E-Commerce Customer Analytics & Churn Prediction

An end-to-end e-commerce analytics project analyzing 100K+ transaction records to uncover purchasing patterns, segment customers by RFM scoring, identify churn drivers, and visualize customer lifetime value using SQL, Python, and Tableau.

## Project Overview
This project simulates a real-world e-commerce analytics workflow — from raw data generation to interactive dashboard — designed to surface actionable insights for business and marketing teams.

## Tech Stack
- **Python** (Pandas, NumPy, Matplotlib, Seaborn) - data generation, RFM scoring, analysis
- **SQL** (SQLite) - querying, joining, and aggregating across multiple tables
- **Tableau** - interactive dashboard with CLV, churn, RFM, and revenue visualizations
- **Excel** (openpyxl) - ad hoc reporting and data exports
- **Git** - version control

## Dataset
Synthetic dataset generated to mirror real e-commerce data:
- 5,000 customers across 4 regions and 3 segments (Premium, Standard, Budget)
- 200 products across 7 categories
- 100,000 transactions over 2 years

## Key Analyses

### RFM Scoring
Customers scored on Recency, Frequency, and Monetary dimensions (1-5 each) and segmented into:
- Champions (score 13-15)
- Loyal Customers (score 10-12)
- At Risk (score 7-9)
- Lost (score below 7)

### Churn Analysis
- Overall churn rate: 18.8%
- Churn identified by days since last purchase threshold
- Churn rate broken down by customer segment and region

### Customer Lifetime Value
- CLV calculated as total revenue per customer
- Compared across Premium, Standard, and Budget segments

### Cohort Retention
- Customers grouped by signup month
- Retention tracked over 12 months since signup
- Visualized as a heatmap

## Key Insights
- Electronics was the top revenue category
- Budget segment had the highest average CLV
- Standard segment showed the highest churn rate at ~20%
- 781 customers classified as Champions, 1,198 as Lost

## Dashboard
![EcommerceIQ Dashboard](dashboard.png)

## Project Structure
EcommerceAnalytics/
- generate_data.py       Synthetic data generation (100K transactions)
- analyze.py             RFM scoring, SQL queries, charts, Excel export
- queries.sql            All SQL queries
- data/                  Raw CSV files and SQLite database
- outputs/               Query results, charts, and Excel report
- dashboard.png          Tableau dashboard screenshot

## How to Run
Step 1 - Generate data:
python3 generate_data.py

Step 2 - Run analysis:
python3 analyze.py
