
import sqlite3
import random
from datetime import datetime, timedelta

connection = sqlite3.connect("database/greenleaf.db")
cursor = connection.cursor()

cursor.execute("PRAGMA foreign_keys = ON")

# Check existing data
product_count = cursor.execute(
    "SELECT COUNT(*) FROM products"
).fetchone()[0]

sales_count = cursor.execute(
    "SELECT COUNT(*) FROM sales"
).fetchone()[0]

# Avoid duplicate data
if product_count > 0 or sales_count > 0:
    print("Sample data already exists. Skipping generation!")

else:

    product_names = [
        "Potato", "Tomato", "Onion", "Banana", "Mango",
        "Grapes", "Butter", "Cheese", "Curd", "Paneer",
        "Wheat Flour", "Sugar", "Salt", "Tea", "Coffee",
        "Cooking Oil", "Biscuits", "Chips", "Noodles", "Pasta",
        "Soap", "Shampoo", "Toothpaste", "Detergent",
        "Juice", "Cold Drink", "Eggs", "Chicken",
        "Cucumber", "Carrot", "Spinach", "Capsicum",
        "Corn Flakes", "Oats", "Honey", "Jam",
        "Peanut Butter", "Chocolate", "Ice Cream",
        "Toor Dal", "Moong Dal", "Chana Dal"
    ]

    categories = [
        "Fruits", "Vegetables", "Dairy",
        "Bakery", "Grains", "Beverages",
        "Snacks", "Household"
    ]

    # Generate Products
    for name in product_names:

        category = random.choice(categories)
        price = random.randint(20, 300)
        stock = random.randint(50, 100)
        reorder = random.randint(5, 15)

        expiry = (
            datetime.now() + timedelta(days=random.randint(60, 365))
        ).strftime("%Y-%m-%d")

        cursor.execute("""
            INSERT INTO products
            (name, category, unit_price, stock_qty,
             reorder_level, expiry_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, category, price, stock, reorder, expiry))

    # Get Cashier Users
    users = cursor.execute("""
        SELECT user_id FROM users
        WHERE role = 'cashier'
    """).fetchall()

    if not users:
        raise Exception("Cashier user not found!")

    user_ids = [user[0] for user in users]

    # Generate 496 Sales
    for i in range(496):

        sale_date = (
            datetime.now() - timedelta(days=random.randint(1, 180))
        ).strftime("%Y-%m-%d")

        sale_time = datetime.now().strftime("%H:%M:%S")

        selected_products = cursor.execute("""
            SELECT product_id, unit_price, stock_qty
            FROM products
            WHERE stock_qty > 0
            ORDER BY RANDOM()
            LIMIT 3
        """).fetchall()

        if not selected_products:
            break

        sale_items_data = []
        total_amount = 0

        for product in selected_products:

            product_id, price, stock = product
            quantity = random.randint(1, min(2, stock))

            total_amount += price * quantity

            sale_items_data.append(
                (product_id, quantity, price)
            )

        cursor.execute("""
            INSERT INTO sales
            (sale_date, sale_time, user_id, total_amount, discount)
            VALUES (?, ?, ?, ?, 0)
        """, (
            sale_date,
            sale_time,
            random.choice(user_ids),
            total_amount
        ))

        sale_id = cursor.lastrowid

        for product_id, quantity, price in sale_items_data:

            cursor.execute("""
                INSERT INTO sale_items
                (sale_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
            """, (sale_id, product_id, quantity, price))

            cursor.execute("""
                UPDATE products
                SET stock_qty = stock_qty - ?
                WHERE product_id = ?
            """, (quantity, product_id))

    connection.commit()

    print("Sample Products and Sales Generated Successfully!")

connection.close()
print("Sample Data Script Completed!")
