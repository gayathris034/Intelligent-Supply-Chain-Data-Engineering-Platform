
import pandas as pd
from pathlib import Path

# Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Dataset configuration
datasets = {
    "suppliers": {
        "file": "suppliers.csv",
        "primary_key": "supplier_id"
    },
    "products": {
        "file": "products.csv",
        "primary_key": "product_id"
    },
    "inventory": {
        "file": "inventory.csv",
        "primary_key": "inventory_id"
    },
    "orders": {
        "file": "orders.csv",
        "primary_key": "order_id"
    },
    "shipments": {
        "file": "shipments.csv",
        "primary_key": "shipment_id"
    }
}

# Load all datasets
dataframes = {}

print("\n====================================")
print(" SUPPLY CHAIN DATA PROFILING REPORT")
print("====================================")

for name, config in datasets.items():

    file_path = DATA_DIR / config["file"]

    print(f"\nDataset: {name.upper()}")

    if not file_path.exists():
        print("ERROR: File not found!")
        continue

    df = pd.read_csv(file_path)
    dataframes[name] = df

    print("Total Records:", len(df))
    print("Total Columns:", len(df.columns))

    # Check duplicate records
    duplicates = df.duplicated().sum()
    print("Duplicate Rows:", duplicates)

    # Check duplicate primary keys
    key = config["primary_key"]
    duplicate_keys = df[key].duplicated().sum()
    print("Duplicate Primary Keys:", duplicate_keys)

    # Check missing values
    missing = df.isnull().sum()
    print("Missing Values:")

    if missing.sum() == 0:
        print("No missing values found.")
    else:
        print(missing[missing > 0])

# Check relationships between datasets
print("\n====================================")
print(" REFERENTIAL INTEGRITY CHECK")
print("====================================")

relationships = [
    ("products", "supplier_id", "suppliers", "supplier_id"),
    ("inventory", "product_id", "products", "product_id"),
    ("orders", "product_id", "products", "product_id"),
    ("shipments", "order_id", "orders", "order_id")
]

for child, child_col, parent, parent_col in relationships:

    if child not in dataframes or parent not in dataframes:
        continue

    child_df = dataframes[child]
    parent_df = dataframes[parent]

    invalid = ~child_df[child_col].isin(parent_df[parent_col])

    print(
        f"{child} -> {parent}: "
        f"{invalid.sum()} invalid references"
    )

print("\n====================================")
print(" DATA PROFILING COMPLETED")
print("====================================")
