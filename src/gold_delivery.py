
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"
GOLD_DIR = BASE_DIR / "data" / "gold"

# Create Gold folder
GOLD_DIR.mkdir(parents=True, exist_ok=True)

print("\n====================================")
print(" GOLD LAYER - DELIVERY ANALYTICS")
print("====================================")

# Load Silver datasets
shipments = pd.read_csv(
    SILVER_DIR / "shipments.csv",
    parse_dates=[
        "dispatch_date",
        "expected_delivery",
        "actual_delivery"
    ]
)

# Calculate delivery delay
shipments["delivery_delay_days"] = (
    shipments["actual_delivery"] -
    shipments["expected_delivery"]
).dt.days

# Classify delivery performance
def classify_delivery(row):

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


shipments["delivery_performance"] = shipments.apply(
    classify_delivery,
    axis=1
)

# Select business-ready columns
gold_delivery = shipments[
    [
        "shipment_id",
        "order_id",
        "carrier",
        "dispatch_date",
        "expected_delivery",
        "actual_delivery",
        "shipment_status",
        "delivery_delay_days",
        "delivery_performance",
        "shipping_cost"
    ]
].copy()

# Save Gold dataset
output_file = GOLD_DIR / "gold_delivery_performance.csv"

gold_delivery.to_csv(output_file, index=False)

# Calculate completed deliveries
completed = gold_delivery[
    gold_delivery["actual_delivery"].notna()
]

# Display analytics
print("Total Shipments:", len(gold_delivery))

print("Completed Deliveries:", len(completed))

print(
    "Average Delivery Variance:",
    round(completed["delivery_delay_days"].mean(), 2),
    "days"
)

print(
    "Delayed Deliveries:",
    (gold_delivery["delivery_performance"] == "Delayed").sum()
)

print("\nDelivery Performance Summary:")
print(gold_delivery["delivery_performance"].value_counts())

# Carrier-wise performance
carrier_summary = gold_delivery.groupby(
    "carrier"
).agg(
    total_shipments=("shipment_id", "count"),
    completed_deliveries=("actual_delivery", "count"),
    average_delay_days=("delivery_delay_days", "mean")
).reset_index()

print("\nCarrier-wise Performance:")
print(carrier_summary.round(2).to_string(index=False))

print("\nSaved To:", output_file)

print("\n====================================")
print(" GOLD DELIVERY DATASET CREATED")
print("====================================")
