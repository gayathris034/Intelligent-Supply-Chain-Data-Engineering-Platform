
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"
GOLD_DIR = BASE_DIR / "data" / "gold"

# Create Gold folder
GOLD_DIR.mkdir(parents=True, exist_ok=True)

print("\n====================================")
print(" GOLD LAYER - SALES ANALYTICS")
print("====================================")

# Load Silver datasets
orders = pd.read_csv(
    SILVER_DIR / "orders.csv",
    parse_dates=["order_date"]
)

products = pd.read_csv(
    SILVER_DIR / "products.csv"
)

# Join orders with product details
sales = orders.merge(
    products,
    on="product_id",
    how="left"
)

# Create additional business metrics
sales["calculated_sales"] = (
    sales["quantity"] * sales["unit_price_x"]
)

sales["sales_month"] = (
    sales["order_date"].dt.to_period("M").astype(str)
)

# Select business-ready columns
gold_sales = sales[
    [
        "order_id",
        "customer_id",
        "product_id",
        "product_name",
        "category",
        "order_date",
        "sales_month",
        "quantity",
        "unit_price_x",
        "calculated_sales",
        "order_status"
    ]
].copy()

# Rename columns
gold_sales = gold_sales.rename(
    columns={
        "unit_price_x": "order_unit_price",
        "calculated_sales": "sales_amount"
    }
)

# Save Gold dataset
output_file = GOLD_DIR / "gold_sales.csv"

gold_sales.to_csv(output_file, index=False)

print("Total Sales Records:", len(gold_sales))
print("Total Sales Amount:", gold_sales["sales_amount"].sum())
print("Total Quantity Sold:", gold_sales["quantity"].sum())

print("\nSales by Category:")
print(
    gold_sales.groupby("category")["sales_amount"]
    .sum()
)

print("\nSaved To:", output_file)

print("\n====================================")
print(" GOLD SALES DATASET CREATED")
print("====================================")
