import sqlite3

connection = sqlite3.connect("database/greenleaf.db")

cursor = connection.cursor()

cursor.execute("PRAGMA table_info(sales)")

columns = [column[1] for column in cursor.fetchall()]

if "discount" not in columns:

    connection.execute("""
        ALTER TABLE sales
        ADD COLUMN discount REAL DEFAULT 0
    """)

    print("Discount column added successfully!")

else:
    print("Discount column already exists!")

connection.commit()
connection.close()