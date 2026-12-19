
import pandas as pd
from pathlib import Path
from db_connection import engine

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"

# Read Silver datasets
orders = pd.read_csv(SILVER_DIR / "orders.csv")
shipments = pd.read_csv(SILVER_DIR / "shipments.csv")
inventory = pd.read_csv(SILVER_DIR / "inventory.csv")

# Collect relevant dates
date_columns = [
    orders["order_date"],
    shipments["dispatch_date"],
    shipments["expected_delivery"],
    shipments["actual_delivery"],
    inventory["last_updated"]
]

all_dates = pd.concat(date_columns).dropna()
all_dates = pd.to_datetime(all_dates).dt.normalize().drop_duplicates()

# Create date dimension
df_dates = pd.DataFrame({"full_date": all_dates})

df_dates["date_key"] = (
    df_dates["full_date"].dt.strftime("%Y%m%d").astype(int)
)
df_dates["day"] = df_dates["full_date"].dt.day
df_dates["month"] = df_dates["full_date"].dt.month
df_dates["month_name"] = df_dates["full_date"].dt.strftime("%B")
df_dates["quarter"] = df_dates["full_date"].dt.quarter
df_dates["year"] = df_dates["full_date"].dt.year
df_dates["day_name"] = df_dates["full_date"].dt.strftime("%A")

df_dates = df_dates[
    [
        "date_key", "full_date", "day", "month",
        "month_name", "quarter", "year", "day_name"
    ]
]

# Load into PostgreSQL
with engine.connect() as connection:
    existing_dates = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM public.dim_date"
    ).scalar()

if existing_dates == 0:
    df_dates.to_sql(
        "dim_date",
        engine,
        if_exists="append",
        index=False
    )
    print("Date dimension loaded successfully!")
    print("Total dates:", len(df_dates))
else:
    print("Date dimension already loaded!")
    print("Existing dates:", existing_dates)

engine.dispose()

print("Date dimension loading completed!")
