
import sqlite3
from werkzeug.security import generate_password_hash

# Connect to database
connection = sqlite3.connect("database/greenleaf.db")

# Admin account
admin_username = "admin"
admin_password = "admin123"

# Cashier account
cashier_username = "cashier"
cashier_password = "cashier123"

# Convert passwords into secure hashes
admin_hash = generate_password_hash(admin_password)
cashier_hash = generate_password_hash(cashier_password)

# Insert users into database
connection.execute(
    "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
    (admin_username, admin_hash, "admin")
)

connection.execute(
    "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
    (cashier_username, cashier_hash, "cashier")
)

connection.commit()
connection.close()

print("Admin and Cashier accounts created successfully!")
