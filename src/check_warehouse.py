
from sqlalchemy import text
from db_connection import engine

print("\n================================")
print(" DATA WAREHOUSE TABLES")
print("================================")

with engine.connect() as conn:
    query = text("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)

    tables = conn.execute(query)

    for table in tables:
        print(table[0])

print("\nWarehouse verification completed!")
