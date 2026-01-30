import pandas as pd
from pathlib import Path

# config
input_csv = Path("data/raw/subset/beverage_sales_subset_A.csv")
output_csv = Path("data/processed/clean_subset_A.csv")

# load
df = pd.read_csv(input_csv)

# standardize column names
df.columns = (
    df.columns
    .str.lower()
    .str.strip()
)

# parse date
df["order_date"] = pd.to_datetime(df["order_date"])

#! BUSINESS LOGIC CHECKS
#? Quantity positive
df = df[df["quantity"] > 0]

#? Discount between 0 & 1
df = df[ (df["discount"] >= 0) & (df["discount"] <= 1)]

#! Date Features
df["year"] = df["order_date"].dt.year
df["month"] = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.month_name()
df["weekday"] = df["order_date"].dt.day_name()

#! Save DataFrame
df.to_csv(output_csv, index=False)

# comms
print("✅ Transformatie voltooid")
print(f"📁 Bestand opgeslagen: {output_csv}")
print(f"📊 Aantal rijen: {len(df)}")