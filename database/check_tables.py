
import sqlite3

# Connect database
connection = sqlite3.connect("database/greenleaf.db")

# Get table names
cursor = connection.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""")

tables = cursor.fetchall()

# Display table names
print("Database Tables:")

for table in tables:
    print(table[0])

# Close connection
connection.close()
