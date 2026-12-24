
import sqlite3
from postgres_db import get_db_connection

# Local SQLite database
sqlite_connection = sqlite3.connect("database/greenleaf.db")
sqlite_connection.row_factory = sqlite3.Row

# Neon PostgreSQL database
postgres_connection = get_db_connection()

tables = [
    "users",
    "suppliers",
    "products",
    "sales",
    "sale_items"
]

try:
    sqlite_cursor = sqlite_connection.cursor()
    postgres_cursor = postgres_connection.cursor()

    for table in tables:

        # SQLite se saare records read karo
        sqlite_cursor.execute(f"SELECT * FROM {table}")
        records = sqlite_cursor.fetchall()

        if not records:
            print(f"{table}: No records found")
            continue

        # Column names nikalo
        columns = records[0].keys()
        column_names = ", ".join(columns)
        placeholders = ", ".join(["%s"] * len(columns))

        query = f"""
            INSERT INTO {table} ({column_names})
            VALUES ({placeholders})
            ON CONFLICT DO NOTHING
        """

        # Records PostgreSQL mein insert karo
        for record in records:
            postgres_cursor.execute(
                query,
                tuple(record)
            )

        print(f"{table}: {len(records)} records processed")

    # ID sequences update karo
    for table, column in [
        ("users", "user_id"),
        ("suppliers", "supplier_id"),
        ("products", "product_id"),
        ("sales", "sale_id"),
        ("sale_items", "sale_item_id")
    ]:

        postgres_cursor.execute(f"""
            SELECT setval(
                pg_get_serial_sequence('{table}', '{column}'),
                COALESCE((SELECT MAX({column}) FROM {table}), 1),
                EXISTS(SELECT 1 FROM {table})
            )
        """)

    postgres_connection.commit()

    print("\nMigration completed successfully!")

except Exception as e:

    postgres_connection.rollback()
    print("Migration failed:", e)

finally:

    sqlite_connection.close()
    postgres_connection.close()
