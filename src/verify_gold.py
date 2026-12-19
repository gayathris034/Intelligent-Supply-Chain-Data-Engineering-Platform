
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
GOLD_DIR = BASE_DIR / "data" / "gold"

# Gold datasets
datasets = [
    "gold_sales",
    "gold_inventory",
    "gold_supplier_performance",
    "gold_delivery_performance"
]

print("\n====================================")
print(" GOLD LAYER VERIFICATION REPORT")
print("====================================")

for name in datasets:

    file_path = GOLD_DIR / f"{name}.csv"

    print(f"\nDataset: {name.upper()}")

    # Check file availability
    if not file_path.exists():
        print("ERROR: Gold dataset not found!")
        continue

    # Load Gold dataset
    df = pd.read_csv(file_path)

    # Record and column count
    print("Total Records:", len(df))
    print("Total Columns:", len(df.columns))

    # Duplicate verification
    print("Duplicate Rows:", df.duplicated().sum())

    # Missing value verification
    missing_values = df.isnull().sum()

    print("\nMissing Values:")

    if missing_values.sum() == 0:
        print("No missing values found.")
    else:
        print(missing_values[missing_values > 0])

    # Display columns
    print("\nColumn Names:")
    print(list(df.columns))

print("\n====================================")
print(" GOLD LAYER VERIFICATION COMPLETED")
print("====================================")
