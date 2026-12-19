
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"
GOLD_DIR = BASE_DIR / "data" / "gold"

# Create Gold folder
GOLD_DIR.mkdir(parents=True, exist_ok=True)

print("\n====================================")
print(" GOLD LAYER - SUPPLIER ANALYTICS")
print("====================================")

# Load Silver datasets
suppliers = pd.read_csv(SILVER_DIR / "suppliers.csv")
products = pd.read_csv(SILVER_DIR / "products.csv")
inventory = pd.read_csv(SILVER_DIR / "inventory.csv")

# Join suppliers with products
supplier_data = suppliers.merge(
    products,
    on="supplier_id",
    how="left"
)

# Join inventory information
supplier_data = supplier_data.merge(
    inventory[["product_id", "stock_quantity"]],
    on="product_id",
    how="left"
)

# Calculate supplier performance metrics
supplier_summary = supplier_data.groupby(
    [
        "supplier_id",
        "supplier_name",
        "location",
        "country",
        "rating"
    ],
    as_index=False
).agg(
    total_products=("product_id", "nunique"),
    total_stock=("stock_quantity", "sum")
)

# Replace missing stock with zero
supplier_summary["total_stock"] = (
    supplier_summary["total_stock"].fillna(0)
)

# Categorize supplier ratings
supplier_summary["performance_category"] = supplier_summary[
    "rating"
].apply(
    lambda rating:
        "Excellent" if rating >= 4.5
        else "Good" if rating >= 4.0
        else "Needs Improvement"
)

# Save Gold dataset
output_file = GOLD_DIR / "gold_supplier_performance.csv"

supplier_summary.to_csv(output_file, index=False)

# Display analytics
print("Total Suppliers:", len(supplier_summary))

print(
    "Total Products Supplied:",
    supplier_summary["total_products"].sum()
)

print("\nSupplier Performance Summary:")
print(
    supplier_summary[
        [
            "supplier_name",
            "rating",
            "total_products",
            "total_stock",
            "performance_category"
        ]
    ].to_string(index=False)
)

print("\nPerformance Category Count:")
print(
    supplier_summary["performance_category"].value_counts()
)

print("\nSaved To:", output_file)

print("\n====================================")
print(" GOLD SUPPLIER DATASET CREATED")
print("====================================")
