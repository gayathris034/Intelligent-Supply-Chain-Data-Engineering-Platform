
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"
GOLD_DIR = BASE_DIR / "data" / "gold"

# Create Gold folder
GOLD_DIR.mkdir(parents=True, exist_ok=True)

print("\n====================================")
print(" GOLD LAYER - INVENTORY ANALYTICS")
print("====================================")

# Load Silver datasets
inventory = pd.read_csv(SILVER_DIR / "inventory.csv")
products = pd.read_csv(SILVER_DIR / "products.csv")

# Join inventory with product details
inventory_data = inventory.merge(
    products,
    on="product_id",
    how="left"
)

# Calculate inventory value
inventory_data["inventory_value"] = (
    inventory_data["stock_quantity"] *
    inventory_data["unit_price"]
)

# Identify stock status
inventory_data["stock_status"] = inventory_data.apply(
    lambda row: (
        "Reorder Required"
        if row["stock_quantity"] <= row["reorder_level"]
        else "Stock Available"
    ),
    axis=1
)

# Select business-ready columns
gold_inventory = inventory_data[
    [
        "inventory_id",
        "product_id",
        "product_name",
        "category",
        "warehouse_id",
        "warehouse_location",
        "stock_quantity",
        "reorder_level",
        "unit_price",
        "inventory_value",
        "stock_status"
    ]
].copy()

# Save Gold dataset
output_file = GOLD_DIR / "gold_inventory.csv"

gold_inventory.to_csv(output_file, index=False)

# Display analytics
print("Total Inventory Records:", len(gold_inventory))

print(
    "Total Stock Quantity:",
    gold_inventory["stock_quantity"].sum()
)

print(
    "Total Inventory Value:",
    gold_inventory["inventory_value"].sum()
)

print(
    "\nProducts Requiring Reorder:",
    (gold_inventory["stock_status"] == "Reorder Required").sum()
)

print("\nStock Status Summary:")
print(gold_inventory["stock_status"].value_counts())

print("\nSaved To:", output_file)

print("\n====================================")
print(" GOLD INVENTORY DATASET CREATED")
print("====================================")
