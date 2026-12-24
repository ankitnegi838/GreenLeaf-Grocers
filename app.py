import plotly.express as px
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import check_password_hash
import pandas as pd
import csv
from io import StringIO
from flask import make_response
from datetime import datetime
from database.postgres_db import get_db_connection

# Create Flask application
app = Flask(__name__)

app.secret_key = "greenleaf_secret_key"


# Home page
@app.route("/")
def home():
    return render_template("home.html")



# Login page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = %s",
            (username,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(user["password_hash"], password):

            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            return redirect("/dashboard")

        else:
            flash("Invalid username or password!")

    return render_template("login.html")


# Dashboard 
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] == "admin":
        return render_template("admin_dashboard.html")

    elif session["role"] == "cashier":
        return render_template("cashier_dashboard.html")

    else:
        return redirect("/logout")






# Add Product
@app.route("/add-product", methods=["GET", "POST"])
def add_product():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    if request.method == "POST":

        name = request.form["name"].strip()
        category = request.form["category"].strip()
        unit_price = request.form["unit_price"]
        stock_qty = request.form["stock_qty"]
        reorder_level = request.form["reorder_level"]
        expiry_date = request.form["expiry_date"]

        # Empty Field Validation
        if not name or not category or not unit_price or not stock_qty or not reorder_level:
            flash("Please fill all required fields!", "warning")
            return redirect("/add-product")

        # Number Validation
        try:
            unit_price = float(unit_price)
            stock_qty = int(stock_qty)
            reorder_level = int(reorder_level)

        except ValueError:
            flash("Please enter valid numeric values!", "warning")
            return redirect("/add-product")

        # Price Validation
        if unit_price <= 0 or not unit_price.is_integer():
            flash("Product price must be a positive whole number!", "warning")
            return redirect("/add-product")

        # Stock Validation
        if stock_qty < 0 or reorder_level < 0:
            flash("Stock and reorder level cannot be negative!", "warning")
            return redirect("/add-product")

        # Add Product to PostgreSQL
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO products
            (name, category, unit_price, stock_qty, reorder_level, expiry_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, category, unit_price, stock_qty, reorder_level, expiry_date or None))

        connection.commit()
        cursor.close()
        connection.close()

        flash("Product added successfully!", "success")

        return redirect("/add-product")

    return render_template("add_product.html")



# View and Search Products
@app.route("/view-products")
def view_products():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    search = request.args.get("search", "")

    connection = get_db_connection()
    cursor = connection.cursor()

    if search:

        cursor.execute(
            "SELECT * FROM products WHERE name ILIKE %s",
            ("%" + search + "%",)
        )

    else:

        cursor.execute(
            "SELECT * FROM products"
        )

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("view_products.html", products=products)



# Low Stock Alert
@app.route("/low-stock")
def low_stock():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE stock_qty <= reorder_level
    """)

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("low_stock.html", products=products)




# Near Expiry Products
@app.route("/expiry-alert")
def expiry_alert():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE expiry_date IS NOT NULL
        AND expiry_date <= CURRENT_DATE + INTERVAL '30 days'
        ORDER BY expiry_date
    """)

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("expiry_alert.html", products=products)





# Add Supplier
@app.route("/add-supplier", methods=["GET", "POST"])
def add_supplier():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO suppliers (name, phone, email)
            VALUES (%s, %s, %s)
        """, (name, phone, email))

        connection.commit()
        cursor.close()
        connection.close()

        flash("Supplier added successfully!")

        return redirect("/add-supplier")

    return render_template("add_supplier.html")



# View Suppliers
@app.route("/view-suppliers")
def view_suppliers():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM suppliers"
    )

    suppliers = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("view_suppliers.html", suppliers=suppliers)







# Billing System
@app.route("/billing", methods=["GET", "POST"])
def billing():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "cashier":
        return redirect("/dashboard")

    if "cart" not in session:
        session["cart"] = []

    if request.method == "POST":

        product_id = request.form.get("product_id")
        quantity = request.form.get("quantity")

        # Empty Field Validation
        if not product_id or not quantity:
            flash("Please select a product and enter quantity!", "warning")
            return redirect("/billing")

        # Number Validation
        try:
            product_id = int(product_id)
            quantity = int(quantity)

        except ValueError:
            flash("Please enter valid numeric values!", "warning")
            return redirect("/billing")

        # Positive Quantity Validation
        if product_id <= 0 or quantity <= 0:
            flash("Please enter a valid product and quantity!", "warning")
            return redirect("/billing")

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM products WHERE product_id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        cursor.close()
        connection.close()

        if product is None:
            flash("Product not found!", "error")

        else:
            cart = session["cart"]
            current_quantity = 0

            for item in cart:
                if item["product_id"] == product_id:
                    current_quantity = item["quantity"]

            # Stock Validation
            if current_quantity + quantity > product["stock_qty"]:
                flash("Not enough stock available!", "warning")

            else:
                found = False

                for item in cart:
                    if item["product_id"] == product_id:
                        item["quantity"] += quantity
                        found = True
                        break

                if not found:
                    cart.append({
                        "product_id": product_id,
                        "quantity": quantity
                    })

                session["cart"] = cart
                flash("Product added to bill successfully!", "success")

        return redirect("/billing")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM products WHERE stock_qty > 0"
    )

    products = cursor.fetchall()

    cart_items = []
    total_amount = 0

    for item in session["cart"]:

        cursor.execute(
            "SELECT * FROM products WHERE product_id = %s",
            (item["product_id"],)
        )

        product = cursor.fetchone()

        if product:
            item_total = product["unit_price"] * item["quantity"]

            cart_items.append({
                "name": product["name"],
                "price": product["unit_price"],
                "quantity": item["quantity"],
                "total": item_total
            })

            total_amount += item_total

    cursor.close()
    connection.close()

    discount = session.get("discount", 0)
    discount_amount = total_amount * discount / 100
    final_amount = total_amount - discount_amount

    return render_template(
        "billing.html",
        products=products,
        cart_items=cart_items,
        total_amount=total_amount,
        discount=discount,
        discount_amount=discount_amount,
        final_amount=final_amount
    )



# Apply Discount
@app.route("/apply-discount", methods=["POST"])
def apply_discount():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "cashier":
        return redirect("/dashboard")

    discount = request.form.get("discount", "").strip()

    # Empty Field Validation
    if not discount:
        flash("Please enter discount!", "warning")
        return redirect("/billing")

    # Number Validation
    try:
        discount = float(discount)

    except ValueError:
        flash("Please enter a valid discount!", "warning")
        return redirect("/billing")

    # Discount Range Validation
    if discount < 0 or discount > 100:
        flash("Discount must be between 0 and 100!", "warning")
        return redirect("/billing")

    session["discount"] = discount

    flash("Discount applied successfully!", "success")

    return redirect("/billing")



# Complete Sale
@app.route("/complete-sale", methods=["POST"])
def complete_sale():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "cashier":
        return redirect("/dashboard")

    cart = session.get("cart", [])

    if not cart:
        flash("Cart is empty!")
        return redirect("/billing")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        total_amount = 0
        sale_products = []

        for item in cart:

            cursor.execute(
                "SELECT * FROM products WHERE product_id = %s FOR UPDATE",
                (item["product_id"],)
            )

            product = cursor.fetchone()

            if product is None:
                raise ValueError("Product not found!")

            quantity = item["quantity"]

            if quantity <= 0 or quantity > product["stock_qty"]:
                raise ValueError("Insufficient stock for " + product["name"])

            item_total = product["unit_price"] * quantity
            total_amount += item_total

            sale_products.append({
                "product_id": product["product_id"],
                "quantity": quantity,
                "price": product["unit_price"]
            })

        discount = session.get("discount", 0)
        discount_amount = total_amount * discount / 100
        final_amount = total_amount - discount_amount

        from datetime import datetime

        current_time = datetime.now()

        cursor.execute(
            """
            INSERT INTO sales
            (sale_date, sale_time, user_id, total_amount, discount)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING sale_id
            """,
            (
                current_time.date(),
                current_time.time(),
                session["user_id"],
                final_amount,
                discount
            )
        )

        sale_id = cursor.fetchone()["sale_id"]

        for item in sale_products:

            cursor.execute(
                """
                INSERT INTO sale_items
                (sale_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    sale_id,
                    item["product_id"],
                    item["quantity"],
                    item["price"]
                )
            )

            cursor.execute(
                """
                UPDATE products
                SET stock_qty = stock_qty - %s
                WHERE product_id = %s
                """,
                (item["quantity"], item["product_id"])
            )

        connection.commit()

        session["cart"] = []
        session["discount"] = 0

        flash("Sale completed successfully!")

    except Exception as error:
        connection.rollback()
        flash(str(error))

    finally:
        cursor.close()
        connection.close()

    return redirect("/billing")




# View Sales
@app.route("/view-sales")
def view_sales():

    if "user_id" not in session:
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            sales.sale_id,
            sales.sale_date,
            sales.sale_time,
            users.username,
            sales.total_amount,
            sales.discount
        FROM sales
        JOIN users ON sales.user_id = users.user_id
        ORDER BY sales.sale_id DESC
    """)

    sales = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("view_sales.html", sales=sales)



# View Sale Details
@app.route("/sale-details/<int:sale_id>")
def sale_details(sale_id):

    if "user_id" not in session:
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM sales
        WHERE sale_id = %s
    """, (sale_id,))

    sale = cursor.fetchone()

    cursor.execute("""
        SELECT
            products.name,
            sale_items.quantity,
            sale_items.price,
            (sale_items.quantity * sale_items.price) AS item_total
        FROM sale_items
        JOIN products
        ON sale_items.product_id = products.product_id
        WHERE sale_items.sale_id = %s
    """, (sale_id,))

    items = cursor.fetchall()

    cursor.close()
    connection.close()

    if sale is None:
        return "Sale not found!"

    return render_template(
        "sale_details.html",
        sale=sale,
        items=items
    )





# Export Sales Report
@app.route("/export-sales")
def export_sales():

    if "user_id" not in session:
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            sales.sale_id,
            sales.sale_date,
            sales.sale_time,
            users.username,
            sales.discount,
            sales.total_amount
        FROM sales
        JOIN users ON sales.user_id = users.user_id
        ORDER BY sales.sale_id DESC
    """)

    sales = cursor.fetchall()

    cursor.close()
    connection.close()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Sale ID",
        "Date",
        "Time",
        "Cashier",
        "Discount",
        "Final Amount"
    ])

    for sale in sales:
        writer.writerow([
            sale["sale_id"],
            sale["sale_date"],
            sale["sale_time"],
            sale["username"],
            sale["discount"],
            sale["total_amount"]
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=sales_report.csv"
    response.headers["Content-Type"] = "text/csv"

    return response





# Import Products from CSV
@app.route("/import-products", methods=["GET", "POST"])
def import_products():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please select a CSV file!", "error")
            return redirect("/import-products")

        if not file.filename.lower().endswith(".csv"):
            flash("Please upload a CSV file only!", "error")
            return redirect("/import-products")

        connection = None
        cursor = None

        try:
            csv_data = csv.DictReader(
                file.stream.read().decode("utf-8-sig").splitlines()
            )

            # Check CSV Headers
            required_columns = [
                "name", "category", "unit_price",
                "stock_qty", "reorder_level", "expiry_date"
            ]

            if not csv_data.fieldnames:
                raise ValueError("CSV file is empty!")

            csv_data.fieldnames = [
                field.strip() for field in csv_data.fieldnames
            ]

            if not all(column in csv_data.fieldnames for column in required_columns):
                raise ValueError("CSV file has incorrect columns!")

            connection = get_db_connection()
            cursor = connection.cursor()

            row_count = 0

            for row in csv_data:

                name = (row.get("name") or "").strip()
                category = (row.get("category") or "").strip()
                unit_price = row.get("unit_price", "").strip()
                stock_qty = row.get("stock_qty", "").strip()
                reorder_level = row.get("reorder_level", "").strip()
                expiry_date = (row.get("expiry_date") or "").strip()

                # Empty Field Validation
                if not name or not category or not unit_price or not stock_qty or not reorder_level:
                    raise ValueError("Some required fields are empty!")

                # Number Validation
                try:
                    unit_price = float(unit_price)
                    stock_qty = int(stock_qty)
                    reorder_level = int(reorder_level)

                except ValueError:
                    raise ValueError("Invalid numeric values in CSV!")

                # Positive Value Validation
                if unit_price <= 0 or not unit_price.is_integer():
                    raise ValueError("Product price must be a positive whole number!")

                if stock_qty < 0 or reorder_level < 0:
                    raise ValueError("Stock and reorder level cannot be negative!")

                # Expiry Date Validation
                if expiry_date:
                    try:
                        datetime.strptime(expiry_date, "%Y-%m-%d")
                    except ValueError:
                        raise ValueError("Expiry date must be in YYYY-MM-DD format!")

                cursor.execute("""
                    INSERT INTO products
                    (name, category, unit_price, stock_qty, reorder_level, expiry_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    name,
                    category,
                    unit_price,
                    stock_qty,
                    reorder_level,
                    expiry_date or None
                ))

                row_count += 1

            if row_count == 0:
                raise ValueError("CSV file has no product records!")

            connection.commit()

            flash("Products imported successfully!", "success")

        except Exception as e:

            if connection:
                connection.rollback()

            flash("Error importing CSV: " + str(e), "error")

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

        return redirect("/import-products")

    return render_template("import_products.html")




# Analytics Dashboard
@app.route("/analytics")
def analytics():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    connection = get_db_connection()
    cursor = connection.cursor()

    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    # Function to Convert SQL Data into Pandas DataFrame
    def read_query(query, params=()):

        cursor.execute(query, params)

        columns = [description[0] for description in cursor.description]

        data = cursor.fetchall()

        return pd.DataFrame(data, columns=columns)

    # Date Filter Function
    def date_filter(column):

        condition = ""
        params = []

        if from_date:
            condition += f" AND {column} >= %s"
            params.append(from_date)

        if to_date:
            condition += f" AND {column} <= %s"
            params.append(to_date)

        return condition, params

    # Sales Data with Date Filter
    sales_condition, sales_params = date_filter("sale_date")

    sales_data = read_query(
        "SELECT * FROM sales WHERE 1=1" + sales_condition,
        sales_params
    )

    # Total Revenue
    total_revenue = sales_data["total_amount"].sum()

    # Total Bills
    total_sales = len(sales_data)

    # Average Bill
    if total_sales > 0:
        average_bill = total_revenue / total_sales
    else:
        average_bill = 0

    # Low Stock Products
    low_stock = read_query("""
        SELECT * FROM products
        WHERE stock_qty <= reorder_level
    """)

    low_stock_count = len(low_stock)

    # Stock Turnover
    total_quantity_sold = read_query("""
        SELECT COALESCE(SUM(si.quantity), 0) AS total_sold
        FROM sale_items si
        JOIN sales s ON si.sale_id = s.sale_id
        WHERE 1=1
    """ + date_filter("s.sale_date")[0], date_filter("s.sale_date")[1])

    total_quantity_sold = total_quantity_sold["total_sold"][0]

    current_stock = read_query("""
        SELECT COALESCE(SUM(stock_qty), 0) AS total_stock
        FROM products
    """)

    current_stock = current_stock["total_stock"][0]

    if current_stock > 0:
        stock_turnover = total_quantity_sold / current_stock
    else:
        stock_turnover = 0

    # Daily Sales Analysis
    daily_condition, daily_params = date_filter("sale_date")

    daily_sales = read_query("""
        SELECT
            sale_date,
            SUM(total_amount) AS revenue,
            COUNT(sale_id) AS total_bills
        FROM sales
        WHERE 1=1
    """ + daily_condition + """
        GROUP BY sale_date
        ORDER BY sale_date DESC
    """, daily_params)

    daily_sales = daily_sales.to_dict("records")

    # Monthly Sales Analysis
    monthly_condition, monthly_params = date_filter("sale_date")

    monthly_sales = read_query("""
        SELECT
            TO_CHAR(sale_date, 'YYYY-MM') AS month,
            SUM(total_amount) AS revenue,
            COUNT(sale_id) AS total_bills
        FROM sales
        WHERE 1=1
    """ + monthly_condition + """
        GROUP BY TO_CHAR(sale_date, 'YYYY-MM')
        ORDER BY month
    """, monthly_params)

    # Monthly Revenue Chart
    monthly_chart = px.bar(
        monthly_sales,
        x="month",
        y="revenue",
        title="Monthly Revenue Analysis",
        labels={
            "month": "Month",
            "revenue": "Revenue (Rs.)"
        }
    )

    monthly_chart_html = monthly_chart.to_html(full_html=False)

    monthly_sales = monthly_sales.to_dict("records")

    # Top 10 Best-Selling Products
    top_condition, top_params = date_filter("sales.sale_date")

    top_products = read_query("""
        SELECT
            products.name,
            SUM(sale_items.quantity) AS total_quantity,
            SUM(
                sale_items.quantity * sale_items.price *
                (1 - COALESCE(sales.discount, 0) / 100.0)
            ) AS total_revenue
        FROM sale_items
        JOIN products
            ON sale_items.product_id = products.product_id
        JOIN sales
            ON sale_items.sale_id = sales.sale_id
        WHERE 1=1
    """ + top_condition + """
        GROUP BY products.product_id, products.name
        ORDER BY total_quantity DESC
        LIMIT 10
    """, top_params)

    top_products = top_products.to_dict("records")

    # Category-wise Sales Analysis
    category_condition, category_params = date_filter("sales.sale_date")

    category_sales = read_query("""
        SELECT
            products.category,
            SUM(
                sale_items.quantity * sale_items.price *
                (1 - COALESCE(sales.discount, 0) / 100.0)
            ) AS revenue
        FROM sale_items
        JOIN products
            ON sale_items.product_id = products.product_id
        JOIN sales
            ON sale_items.sale_id = sales.sale_id
        WHERE 1=1
    """ + category_condition + """
        GROUP BY products.category
        ORDER BY revenue DESC
    """, category_params)

    # Category-wise Sales Pie Chart
    category_chart = px.pie(
        category_sales,
        names="category",
        values="revenue",
        title="Category-wise Revenue Distribution",
        hole=0.4
    )

    category_chart_html = category_chart.to_html(full_html=False)

    # Top Category Share
    if not category_sales.empty:

        total_category_revenue = category_sales["revenue"].sum()

        top_category_revenue = category_sales.iloc[0]["revenue"]

        if total_category_revenue > 0:
            top_category_share = (
                top_category_revenue / total_category_revenue
            ) * 100
        else:
            top_category_share = 0

    else:
        top_category_share = 0

    category_sales = category_sales.to_dict("records")

    # Slow Moving Products (Last 30 Days)
    slow_products = read_query("""
        SELECT
            p.product_id,
            p.name,
            p.stock_qty,
            COALESCE(SUM(
                CASE
                    WHEN s.sale_id IS NOT NULL THEN si.quantity
                    ELSE 0
                END
            ), 0) AS total_sold
        FROM products p
        LEFT JOIN sale_items si
            ON p.product_id = si.product_id
        LEFT JOIN sales s
            ON si.sale_id = s.sale_id
            AND s.sale_date >= CURRENT_DATE - INTERVAL '30 days'
        GROUP BY p.product_id, p.name, p.stock_qty
        HAVING COALESCE(SUM(
            CASE
                WHEN s.sale_id IS NOT NULL THEN si.quantity
                ELSE 0
            END
        ), 0) <= 2
        ORDER BY total_sold ASC, p.stock_qty DESC
    """)

    slow_products = slow_products.to_dict("records")

    cursor.close()
    connection.close()

    # Display Analytics Dashboard
    return render_template(
        "analytics.html",
        total_revenue=total_revenue,
        total_sales=total_sales,
        average_bill=average_bill,
        from_date=from_date,
        to_date=to_date,
        low_stock_count=low_stock_count,
        stock_turnover=stock_turnover,
        top_category_share=top_category_share,
        monthly_sales=monthly_sales,
        daily_sales=daily_sales,
        monthly_chart_html=monthly_chart_html,
        top_products=top_products,
        category_sales=category_sales,
        category_chart_html=category_chart_html,
        slow_products=slow_products
    )





# Edit Product
@app.route("/edit-product/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        name = request.form["name"].strip()
        category = request.form["category"].strip()
        unit_price = request.form["unit_price"]
        stock_qty = request.form["stock_qty"]
        reorder_level = request.form["reorder_level"]
        expiry_date = request.form["expiry_date"]

        # Empty Field Validation
        if not name or not category or not unit_price or not stock_qty or not reorder_level:
            connection.close()
            flash("Please fill all required fields!", "warning")
            return redirect(f"/edit-product/{product_id}")

        # Number Validation
        try:
            unit_price = float(unit_price)
            stock_qty = int(stock_qty)
            reorder_level = int(reorder_level)

        except ValueError:
            connection.close()
            flash("Please enter valid numeric values!", "warning")
            return redirect(f"/edit-product/{product_id}")

        # Positive Value Validation
        if unit_price <= 0 or not unit_price.is_integer():
            connection.close()
            flash("Product price must be a positive whole number!", "warning")
            return redirect(f"/edit-product/{product_id}")

        if stock_qty < 0 or reorder_level < 0:
            connection.close()
            flash("Stock and reorder level cannot be negative!", "warning")
            return redirect(f"/edit-product/{product_id}")

        # Update Product
        cursor.execute("""
            UPDATE products
            SET name = %s, category = %s, unit_price = %s,
                stock_qty = %s, reorder_level = %s, expiry_date = %s
            WHERE product_id = %s
        """, (
            name, category, unit_price, stock_qty,
            reorder_level, expiry_date or None, product_id
        ))

        connection.commit()
        cursor.close()
        connection.close()

        flash("Product updated successfully!", "success")

        return redirect("/view-products")

    cursor.execute(
        "SELECT * FROM products WHERE product_id = %s",
        (product_id,)
    )

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if product is None:
        return "Product not found!"

    return render_template("edit_product.html", product=product)



# Delete Product
@app.route("/delete-product/<int:product_id>")
def delete_product(product_id):

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return redirect("/dashboard")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM products WHERE product_id = %s",
        (product_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    flash("Product deleted successfully!")

    return redirect("/view-products")



# Logout page
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# Run application
if __name__ == "__main__":
    app.run(debug=True)
