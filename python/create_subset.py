import pandas as pd
from pathlib import Path

# CONFIG
input_csv = Path("data/raw/Total/synthetic_beverage_sales_data.csv")
output_csv = Path("data/raw/subset/beverage_sales_subset_A.csv")
rows = 200000
random_state = 42


# LOAD & SAMPLE
df = pd.read_csv(input_csv)
df_subset = df.sample(
    n = rows,
    random_state=random_state
)

# SAVE
df_subset.to_csv(output_csv, index=False)

# comms
print(f"✅ Subset opgeslagen: {output_csv}")
print(f"📊 Aantal rijen: {len(df_subset)}")