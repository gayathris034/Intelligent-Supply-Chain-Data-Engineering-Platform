
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SILVER_DIR = DATA_DIR / "silver"

# Create Silver folder
SILVER_DIR.mkdir(parents=True, exist_ok=True)

# Dataset names
datasets = [
    "suppliers",
    "products",
    "inventory",
    "orders",
    "shipments"
]

# Date columns in each dataset
date_columns = {
    "inventory": ["last_updated"],
    "orders": ["order_date"],
    "shipments": [
        "dispatch_date",
        "expected_delivery",
        "actual_delivery"
    ]
}

# Numeric columns in each dataset
numeric_columns = {
    "suppliers": ["rating"],
    "products": ["unit_price"],
    "inventory": ["stock_quantity", "reorder_level"],
    "orders": ["quantity", "unit_price", "total_amount"],
    "shipments": ["shipping_cost"]
}

print("\n====================================")
print(" SUPPLY CHAIN DATA CLEANING")
print("====================================")

for name in datasets:

    input_file = DATA_DIR / f"{name}.csv"
    output_file = SILVER_DIR / f"{name}.csv"

    # Check whether input file exists
    if not input_file.exists():
        print(f"ERROR: {name}.csv not found!")
        continue

    # Load raw data
    df = pd.read_csv(input_file)

    print(f"\nCleaning dataset: {name.upper()}")

    # Clean column names
    df.columns = df.columns.str.strip()

    # Clean text columns
    for column in df.select_dtypes(include=["str"]).columns:
        df[column] = df[column].str.strip()

    # Convert date columns
    for column in date_columns.get(name, []):
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # Convert numeric columns
    for column in numeric_columns.get(name, []):
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)

    # Save cleaned dataset
    df.to_csv(output_file, index=False, date_format="%Y-%m-%d")

    print("Original Records:", before)
    print("Duplicate Rows Removed:", removed)
    print("Cleaned Records:", len(df))
    print("Saved To:", output_file)

print("\n====================================")
print(" DATA CLEANING COMPLETED")
print(" SILVER LAYER CREATED")
print("====================================")
