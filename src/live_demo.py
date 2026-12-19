
from sqlalchemy import text
from db_connection import engine

print("\n==========================================")
print(" INTELLIGENT SUPPLY CHAIN DATA PLATFORM")
print("          LIVE ANALYTICS")
print("==========================================")

with engine.connect() as conn:

    # 1. Overall Sales Summary
    sales_query = text("""
        SELECT
            COUNT(*) AS total_orders,
            SUM(quantity) AS total_quantity,
            SUM(sales_amount) AS total_sales
        FROM fact_sales
    """)

    result = conn.execute(sales_query).fetchone()

    print("\n--- 1. OVERALL SALES SUMMARY ---")
    print("Total Orders   :", result[0])
    print("Total Quantity :", result[1])
    print("Total Sales    : Rs.", result[2])

    # 2. Category-wise Sales
    category_query = text("""
        SELECT
            p.category,
            SUM(f.sales_amount) AS revenue
        FROM fact_sales f
        JOIN dim_product p
            ON f.product_id = p.product_id
        GROUP BY p.category
        ORDER BY revenue DESC
    """)

    print("\n--- 2. CATEGORY-WISE SALES ---")

    categories = conn.execute(category_query)

    for row in categories:
        print(row[0], ":", "Rs.", row[1])

    # 3. Inventory Risk Analysis
    inventory_query = text("""
        SELECT
            COUNT(*) AS total_products,
            SUM(
                CASE
                    WHEN stock_quantity <= reorder_level
                    THEN 1 ELSE 0
                END
            ) AS reorder_required
        FROM fact_inventory
    """)

    inventory = conn.execute(inventory_query).fetchone()

    print("\n--- 3. INVENTORY RISK ANALYSIS ---")
    print("Total Inventory Records :", inventory[0])
    print("Products Requiring Reorder :", inventory[1])

    # 4. Delivery Performance
    delivery_query = text("""
        SELECT
            shipment_status,
            COUNT(*) AS shipment_count
        FROM fact_delivery
        GROUP BY shipment_status
        ORDER BY shipment_count DESC
    """)

    print("\n--- 4. DELIVERY PERFORMANCE ---")

    deliveries = conn.execute(delivery_query)

    for row in deliveries:
        print(row[0], ":", row[1])

print("\n==========================================")
print(" LIVE ANALYTICS EXECUTION COMPLETED!")
print("==========================================")

