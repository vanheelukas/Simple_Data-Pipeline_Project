import sqlite3
import pandas as pd
from pathlib import Path

# =========================
# PATHS
# =========================
DB_PATH = Path("sql/sales.db")
CSV_PATH = Path("data/processed/clean_subset_A.csv")

# =========================
# LOAD CSV
# =========================
df = pd.read_csv(CSV_PATH)

# Kleine cleanup (veilig)
df["weekday"] = df["weekday"].str.strip()

conn = sqlite3.connect(DB_PATH)

# =========================
# DIM DATE
# =========================
dim_date = df[[
    "order_date",
    "year",
    "month",
    "month_name",
    "weekday"
]].drop_duplicates().reset_index(drop=True)

dim_date["date_id"] = dim_date.index + 1

dim_date.to_sql(
    "dim_date",
    conn,
    if_exists="append",
    index=False
)

# =========================
# DIM PRODUCT
# =========================
dim_product = df[[
    "product",
    "category"
]].drop_duplicates().reset_index(drop=True)

dim_product["product_id"] = dim_product.index + 1

dim_product.to_sql(
    "dim_product",
    conn,
    if_exists="append",
    index=False
)

# =========================
# DIM CUSTOMER
# =========================
dim_customer = df[[
    "customer_id",
    "customer_type"
]].drop_duplicates().reset_index(drop=True)

dim_customer["customer_code"] = dim_customer["customer_id"]
dim_customer["customer_id"] = dim_customer.index + 1

dim_customer.to_sql(
    "dim_customer",
    conn,
    if_exists="append",
    index=False
)

# =========================
# DIM REGION
# =========================
dim_region = df[["region"]].drop_duplicates().reset_index(drop=True)
dim_region["region_id"] = dim_region.index + 1

dim_region.to_sql(
    "dim_region",
    conn,
    if_exists="append",
    index=False
)

# =========================
# BUILD FACT TABLE
# =========================
fact = df.merge(
    dim_date,
    on=["order_date", "year", "month", "month_name", "weekday"]
)

fact = fact.merge(
    dim_product,
    on=["product", "category"]
)

fact = fact.merge(
    dim_customer,
    left_on="customer_id",
    right_on="customer_code",
    suffixes=("", "_dim")
)

fact = fact.merge(
    dim_region,
    on="region"
)

# =========================
# FINAL FACT SELECTION
# =========================
fact_sales = fact[[
    "order_id",
    "date_id",
    "product_id",
    "customer_id_dim",
    "region_id",
    "unit_price",
    "quantity",
    "discount",
    "total_price"
]].rename(columns={
    "customer_id_dim": "customer_id"
})

fact_sales.to_sql(
    "fact_sales",
    conn,
    if_exists="append",
    index=False
)

conn.close()

print("✅ SQLite database succesvol gevuld")
