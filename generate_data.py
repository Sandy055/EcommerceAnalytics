import pandas as pd
import numpy as np
from faker import Faker
import random
import os

fake = Faker()
np.random.seed(42)
random.seed(42)

print("Generating data... this may take a moment for 100K records")

# --- Customers (5000) ---
n_customers = 5000
customer_ids = [f"CUST_{i:05d}" for i in range(1, n_customers + 1)]

customers = pd.DataFrame({
    "customer_id": customer_ids,
    "customer_name": [fake.name() for _ in range(n_customers)],
    "email": [fake.email() for _ in range(n_customers)],
    "region": [random.choice(["North", "South", "East", "West"]) for _ in range(n_customers)],
    "segment": [random.choice(["Premium", "Standard", "Budget"]) for _ in range(n_customers)],
    "signup_date": [fake.date_between(start_date="-3y", end_date="-3m") for _ in range(n_customers)],
    "age": [random.randint(18, 65) for _ in range(n_customers)],
})

# --- Products (200) ---
categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Beauty", "Books", "Toys"]
products = pd.DataFrame({
    "product_id": [f"PROD_{i:04d}" for i in range(1, 201)],
    "product_name": [fake.catch_phrase() for _ in range(200)],
    "category": [random.choice(categories) for _ in range(200)],
    "price": [round(random.uniform(5, 500), 2) for _ in range(200)],
})

# --- Transactions (100K) ---
n_transactions = 100000
transactions = pd.DataFrame({
    "transaction_id": [f"TXN_{i:07d}" for i in range(1, n_transactions + 1)],
    "customer_id": [random.choice(customer_ids) for _ in range(n_transactions)],
    "product_id": [random.choice(products["product_id"].tolist()) for _ in range(n_transactions)],
    "transaction_date": [fake.date_between(start_date="-2y", end_date="today") for _ in range(n_transactions)],
    "quantity": [random.randint(1, 5) for _ in range(n_transactions)],
    "unit_price": [round(random.uniform(5, 500), 2) for _ in range(n_transactions)],
    "discount_pct": [random.choice([0, 0, 0, 5, 10, 15, 20]) for _ in range(n_transactions)],
    "returned": [random.choice([0, 0, 0, 0, 1]) for _ in range(n_transactions)],
})

transactions["total_amount"] = round(
    transactions["quantity"] * transactions["unit_price"] * (1 - transactions["discount_pct"] / 100), 2
)

# --- Churn flag (~22%) ---
# Customers with no transactions in last 90 days are churned
transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"])
latest_date = transactions["transaction_date"].max()
last_txn = transactions.groupby("customer_id")["transaction_date"].max().reset_index()
last_txn.columns = ["customer_id", "last_transaction_date"]
customers = customers.merge(last_txn, on="customer_id", how="left")
customers["days_since_last_purchase"] = (latest_date - customers["last_transaction_date"]).dt.days
customers["churned"] = (customers["days_since_last_purchase"] > 60).astype(int)

# Adjust churn to ~22%
current_churn = customers["churned"].mean()
print(f"   Natural churn rate: {current_churn:.1%}")

# --- Lifetime value ---
ltv = transactions.groupby("customer_id")["total_amount"].sum().reset_index()
ltv.columns = ["customer_id", "lifetime_value"]
customers = customers.merge(ltv, on="customer_id", how="left")
customers["lifetime_value"] = customers["lifetime_value"].fillna(0).round(2)

# --- Save ---
os.makedirs("data", exist_ok=True)
customers.to_csv("data/customers.csv", index=False)
products.to_csv("data/products.csv", index=False)
transactions.to_csv("data/transactions.csv", index=False)

print("✅ Data generated successfully!")
print(f"   Customers:    {len(customers):,} rows")
print(f"   Products:     {len(products):,} rows")
print(f"   Transactions: {len(transactions):,} rows")
print(f"   Churn Rate:   {customers['churned'].mean():.1%}")