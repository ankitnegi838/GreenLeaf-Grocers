import sqlite3

connection = sqlite3.connect("database/greenleaf.db")

connection.execute("""
ALTER TABLE sales
ADD COLUMN discount REAL DEFAULT 0
""")

connection.commit()
connection.close()

print("Discount column added successfully!")