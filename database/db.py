
import sqlite3

# Database connection
connection = sqlite3.connect("database/greenleaf.db")

# Enable foreign key support
connection.execute("PRAGMA foreign_keys = ON")

# Read SQL file
with open("database/schema.sql", "r") as file:
    sql_code = file.read()

# Create database tables
connection.executescript(sql_code)

# Save changes
connection.commit()

print("Database created successfully!")
print("All 5 tables created successfully!")

# Close database connection
connection.close()
