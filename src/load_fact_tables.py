
import pandas as pd
from pathlib import Path
from db_connection import engine

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"


# =================================
# 1. LOAD SALES FACT TABLE
# =================================

df_sales = pd.read_csv(SILVER_DIR / "orders.csv")

df_sales["date_key"] = pd.to_datetime(
    df_sales["order_date"]
).dt.strftime("%Y%m%d").astype(int)

df_sales = df_sales[
    [
        "order_id",
        "product_id",
        "date_key",
        "customer_id",
        "quantity",
        "unit_price",
        "total_amount",
        "order_status"
    ]
]

df_sales = df_sales.rename(
    columns={"total_amount": "sales_amount"}
)

with engine.connect() as connection:
    existing_sales = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.fact_sales"
    ).scalar()

if existing_sales == 0:
    df_sales.to_sql(
        "fact_sales",
        engine,
        if_exists="append",
        index=False
    )

    print("Sales fact table loaded successfully!")
    print("Total sales records:", len(df_sales))

else:
    print("Sales fact table already loaded!")
    print("Existing records:", existing_sales)


# =================================
# 2. LOAD INVENTORY FACT TABLE
# =================================

df_inventory = pd.read_csv(SILVER_DIR / "inventory.csv")
df_products = pd.read_csv(SILVER_DIR / "products.csv")

df_inventory = df_inventory.merge(
    df_products[["product_id", "unit_price"]],
    on="product_id",
    how="left"
)

df_inventory["date_key"] = pd.to_datetime(
    df_inventory["last_updated"]
).dt.strftime("%Y%m%d").astype(int)

df_inventory["inventory_value"] = (
    df_inventory["stock_quantity"] *
    df_inventory["unit_price"]
)

df_inventory["stock_status"] = df_inventory.apply(
    lambda row: "Reorder Required"
    if row["stock_quantity"] <= row["reorder_level"]
    else "Stock Available",
    axis=1
)

df_inventory = df_inventory[
    [
        "inventory_id",
        "product_id",
        "warehouse_id",
        "date_key",
        "stock_quantity",
        "reorder_level",
        "inventory_value",
        "stock_status"
    ]
]

with engine.connect() as connection:
    existing_inventory = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.fact_inventory"
    ).scalar()

if existing_inventory == 0:
    df_inventory.to_sql(
        "fact_inventory",
        engine,
        if_exists="append",
        index=False
    )

    print("\nInventory fact table loaded successfully!")
    print("Total inventory records:", len(df_inventory))

else:
    print("\nInventory fact table already loaded!")
    print("Existing records:", existing_inventory)


# =================================
# 3. LOAD DELIVERY FACT TABLE
# =================================

df_delivery = pd.read_csv(SILVER_DIR / "shipments.csv")

df_delivery["dispatch_date_key"] = pd.to_datetime(
    df_delivery["dispatch_date"]
).dt.strftime("%Y%m%d").astype(int)

df_delivery["expected_delivery_date_key"] = pd.to_datetime(
    df_delivery["expected_delivery"]
).dt.strftime("%Y%m%d").astype(int)

actual_dates = pd.to_datetime(
    df_delivery["actual_delivery"],
    errors="coerce"
)

df_delivery["actual_delivery_date_key"] = (
    actual_dates.dt.strftime("%Y%m%d")
)

df_delivery["actual_delivery_date_key"] = (
    df_delivery["actual_delivery_date_key"].apply(
        lambda x: int(x) if pd.notna(x) else None
    )
)

df_delivery["delivery_delay_days"] = (
    actual_dates -
    pd.to_datetime(df_delivery["expected_delivery"])
).dt.days


def get_delivery_performance(row):

    if row["shipment_status"] == "Cancelled":
        return "Cancelled"

    if pd.isna(row["actual_delivery"]):
        return "Pending"

    if row["delivery_delay_days"] < 0:
        return "Early"

    elif row["delivery_delay_days"] == 0:
        return "On Time"

    else:
        return "Delayed"


df_delivery["delivery_performance"] = df_delivery.apply(
    get_delivery_performance,
    axis=1
)

df_delivery = df_delivery[
    [
        "shipment_id",
        "order_id",
        "dispatch_date_key",
        "expected_delivery_date_key",
        "actual_delivery_date_key",
        "carrier",
        "shipping_cost",
        "shipment_status",
        "delivery_delay_days",
        "delivery_performance"
    ]
]

with engine.connect() as connection:
    existing_delivery = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.fact_delivery"
    ).scalar()

if existing_delivery == 0:
    df_delivery.to_sql(
        "fact_delivery",
        engine,
        if_exists="append",
        index=False
    )

    print("\nDelivery fact table loaded successfully!")
    print("Total delivery records:", len(df_delivery))

else:
    print("\nDelivery fact table already loaded!")
    print("Existing records:", existing_delivery)


engine.dispose()

print("\nFact table loading process completed!")
