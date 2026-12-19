
from sqlalchemy import text
from db_connection import engine

with engine.connect() as conn:
    query = text("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = 'fact_sales'
        ORDER BY ordinal_position
    """)

    results = conn.execute(query)

    print("\n--- FACT SALES TABLE COLUMNS ---")

    for row in results:
        print(row[0], ":", row[1])
