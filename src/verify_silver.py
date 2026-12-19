
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"

# Dataset configuration with date columns
datasets = {
    "suppliers": [],
    "products": [],
    "inventory": ["last_updated"],
    "orders": ["order_date"],
    "shipments": [
        "dispatch_date",
        "expected_delivery",
        "actual_delivery"
    ]
}

print("\n====================================")
print(" SILVER LAYER VERIFICATION REPORT")
print("====================================")

for name, date_columns in datasets.items():

    file_path = SILVER_DIR / f"{name}.csv"

    print(f"\nDataset: {name.upper()}")

    if not file_path.exists():
        print("ERROR: Silver file not found!")
        continue

    # Load Silver dataset
    df = pd.read_csv(file_path)

    # Convert date columns into datetime
    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # Basic verification
    print("Total Records:", len(df))
    print("Total Columns:", len(df.columns))
    print("Duplicate Rows:", df.duplicated().sum())

    # Missing value verification
    missing_values = df.isnull().sum()

    print("\nMissing Values:")

    if missing_values.sum() == 0:
        print("No missing values found.")
    else:
        print(missing_values[missing_values > 0])

    # Data type verification
    print("\nColumn Data Types:")
    print(df.dtypes)

print("\n====================================")
print(" SILVER LAYER VERIFICATION COMPLETED")
print("====================================")

