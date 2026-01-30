import pandas as pd 
from pathlib import Path

data_path = Path("data/raw/subset/beverage_sales_subset_A.csv")

df = pd.read_csv(data_path)

# shape dataset
print("\n Shape: ",df.shape)

# columns dataset
print("\n Kolommen:")
print(df.columns)

# eerste rijen
print("\n Eerste 5 rijen:")
print(df.head())

# Ontbrekende waarden
print('\n Ontbrekende waarden:')
print(df.isnull().sum())

# Datatypes
print('\n Datatypes:')
print(df.dtypes)
