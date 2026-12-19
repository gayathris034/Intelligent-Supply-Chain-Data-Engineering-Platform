
import pandas as pd
from pathlib import Path
from db_connection import engine

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"


# 1. LOAD PRODUCT DIMENSION
df_products = pd.read_csv(SILVER_DIR / "products.csv")

with engine.connect() as connection:
    existing_products = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.dim_product"
    ).scalar()

if existing_products == 0:
    df_products.to_sql(
        "dim_product", engine, if_exists="append", index=False
    )
    print("Product dimension loaded successfully!")
    print("Total products:", len(df_products))
else:
    print("Product dimension already loaded!")
    print("Existing products:", existing_products)


# 2. LOAD SUPPLIER DIMENSION
df_suppliers = pd.read_csv(SILVER_DIR / "suppliers.csv")

with engine.connect() as connection:
    existing_suppliers = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.dim_supplier"
    ).scalar()

if existing_suppliers == 0:
    df_suppliers.to_sql(
        "dim_supplier", engine, if_exists="append", index=False
    )
    print("Supplier dimension loaded successfully!")
    print("Total suppliers:", len(df_suppliers))
else:
    print("Supplier dimension already loaded!")
    print("Existing suppliers:", existing_suppliers)


# 3. LOAD WAREHOUSE DIMENSION
df_warehouse = pd.read_csv(SILVER_DIR / "inventory.csv")

df_warehouse = df_warehouse[
    ["warehouse_id", "warehouse_location"]
].drop_duplicates()

with engine.connect() as connection:
    existing_warehouses = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.dim_warehouse"
    ).scalar()

if existing_warehouses == 0:
    df_warehouse.to_sql(
        "dim_warehouse", engine, if_exists="append", index=False
    )
    print("Warehouse dimension loaded successfully!")
    print("Total warehouses:", len(df_warehouse))
else:
    print("Warehouse dimension already loaded!")
    print("Existing warehouses:", existing_warehouses)


engine.dispose()

print("\nDimension loading process completed!")
