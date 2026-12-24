import sqlite3
import random
from datetime import datetime, timedelta

# Connect to Database
connection = sqlite3.connect("database/greenleaf.db")
cursor = connection.cursor()

# Enable Foreign Keys
cursor.execute("PRAGMA foreign_keys = ON")

# Generate Additional Products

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

for name in product_names:

    category = random.choice(categories)
    price = random.randint(20, 300)
    stock = random.randint(20, 100)
    reorder = random.randint(5, 15)

    expiry = (
        datetime.now() + timedelta(days=random.randint(60, 365))
    ).strftime("%Y-%m-%d")

    cursor.execute("""
        INSERT INTO products
        (name, category, unit_price, stock_qty, reorder_level, expiry_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, category, price, stock, reorder, expiry))

connection.commit()

print("Additional products added successfully!")






# Generate 496 Sample Sales Records

users = cursor.execute("""
    SELECT user_id FROM users
    WHERE role = 'cashier'
""").fetchall()

if not users:
    print("Cashier user not found!")
    connection.close()
    exit()

user_ids = [user[0] for user in users]

for i in range(496):

    sale_date = (
        datetime.now() - timedelta(days=random.randint(1, 180))
    ).strftime("%Y-%m-%d")

    sale_time = (
        datetime.now() - timedelta(
            hours=random.randint(0, 12),
            minutes=random.randint(0, 59)
        )
    ).strftime("%H:%M:%S")

    selected_products = cursor.execute("""
        SELECT product_id, unit_price, stock_qty
        FROM products
        WHERE stock_qty > 0
        ORDER BY RANDOM()
        LIMIT 3
    """).fetchall()

    if not selected_products:
        print("Stock finished!")
        break

    sale_items_data = []
    total_amount = 0

    for product in selected_products:

        product_id = product[0]
        price = product[1]
        stock = product[2]

        quantity = random.randint(1, min(2, stock))

        item_total = price * quantity
        total_amount += item_total

        sale_items_data.append(
            (product_id, quantity, price)
        )

    cursor.execute("""
        INSERT INTO sales
        (sale_date, sale_time, user_id, total_amount, discount)
        VALUES (?, ?, ?, ?, ?)
    """, (
        sale_date,
        sale_time,
        random.choice(user_ids),
        total_amount,
        0
    ))

    sale_id = cursor.lastrowid

    for item in sale_items_data:

        product_id, quantity, price = item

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

print("496 Sample Sales Records Generated Successfully!")


# Close Database Connection

connection.close()

print("Sample Data Generation Completed!")