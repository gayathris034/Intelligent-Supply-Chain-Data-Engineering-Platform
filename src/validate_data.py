
import pandas as pd
from pathlib import Path
import sys

# =====================================
# PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# =====================================
# LOAD DATASETS
# =====================================

suppliers = pd.read_csv(DATA_DIR / "suppliers.csv")
products = pd.read_csv(DATA_DIR / "products.csv")
inventory = pd.read_csv(DATA_DIR / "inventory.csv")
orders = pd.read_csv(DATA_DIR / "orders.csv")
shipments = pd.read_csv(DATA_DIR / "shipments.csv")

print("\n====================================")
print(" BUSINESS RULE VALIDATION REPORT")
print("====================================")

# Store failed validation checks
failed_checks = []

# 1. Order total validation
invalid_orders = orders[
    orders["total_amount"] != orders["quantity"] * orders["unit_price"]
]
print("\n1. Order Amount Validation")
print("Invalid Orders:", len(invalid_orders))

if len(invalid_orders) > 0:
    failed_checks.append("Order amount validation")

# 2. Product price validation
invalid_prices = products[products["unit_price"] <= 0]
print("\n2. Product Price Validation")
print("Invalid Product Prices:", len(invalid_prices))

if len(invalid_prices) > 0:
    failed_checks.append("Product price validation")

# 3. Inventory stock validation
invalid_stock = inventory[inventory["stock_quantity"] < 0]
print("\n3. Inventory Stock Validation")
print("Negative Stock Records:", len(invalid_stock))

if len(invalid_stock) > 0:
    failed_checks.append("Inventory stock validation")

# 4. Supplier rating validation
invalid_ratings = suppliers[
    (suppliers["rating"] < 1) | (suppliers["rating"] > 5)
]
print("\n4. Supplier Rating Validation")
print("Invalid Supplier Ratings:", len(invalid_ratings))

if len(invalid_ratings) > 0:
    failed_checks.append("Supplier rating validation")

# 5. Order quantity validation
invalid_quantities = orders[orders["quantity"] <= 0]
print("\n5. Order Quantity Validation")
print("Invalid Order Quantities:", len(invalid_quantities))

if len(invalid_quantities) > 0:
    failed_checks.append("Order quantity validation")

# 6. Shipment date validation
shipments["dispatch_date"] = pd.to_datetime(shipments["dispatch_date"])
shipments["expected_delivery"] = pd.to_datetime(shipments["expected_delivery"])
shipments["actual_delivery"] = pd.to_datetime(shipments["actual_delivery"])

invalid_dates = shipments[
    (shipments["expected_delivery"] < shipments["dispatch_date"]) |
    (
        shipments["actual_delivery"].notna() &
        (shipments["actual_delivery"] < shipments["dispatch_date"])
    )
]

print("\n6. Shipment Date Validation")
print("Invalid Shipment Dates:", len(invalid_dates))

if len(invalid_dates) > 0:
    failed_checks.append("Shipment date validation")

# 7. Order status validation
valid_order_statuses = [
    "Delivered", "Shipped", "Processing", "Cancelled"
]

invalid_order_statuses = orders[
    ~orders["order_status"].isin(valid_order_statuses)
]

print("\n7. Order Status Validation")
print("Invalid Order Statuses:", len(invalid_order_statuses))

if len(invalid_order_statuses) > 0:
    failed_checks.append("Order status validation")

# 8. Shipment status validation
valid_shipment_statuses = [
    "Delivered", "Delayed", "In Transit", "Processing", "Cancelled"
]

invalid_shipment_statuses = shipments[
    ~shipments["shipment_status"].isin(valid_shipment_statuses)
]

print("\n8. Shipment Status Validation")
print("Invalid Shipment Statuses:", len(invalid_shipment_statuses))

if len(invalid_shipment_statuses) > 0:
    failed_checks.append("Shipment status validation")

# =====================================
# FINAL QUALITY GATE
# =====================================

print("\n====================================")

if failed_checks:
    print(" DATA QUALITY CHECK FAILED")
    print("Failed Checks:")

    for check in failed_checks:
        print("-", check)

    print("====================================")
    sys.exit(1)

else:
    print(" ALL DATA QUALITY CHECKS PASSED")
    print("====================================")
    sys.exit(0)

