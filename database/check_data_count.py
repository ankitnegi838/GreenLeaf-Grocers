import sqlite3

connection = sqlite3.connect("database/greenleaf.db")

products = connection.execute(
    "SELECT COUNT(*) FROM products"
).fetchone()[0]

sales = connection.execute(
    "SELECT COUNT(*) FROM sales"
).fetchone()[0]

print("Total Products:", products)
print("Total Sales Records:", sales)

connection.close()