
import pytest
import sqlite3
import app as app_module

from werkzeug.security import generate_password_hash


@pytest.fixture
def client(tmp_path, monkeypatch):

    # Create separate test database
    test_db = tmp_path / "test_greenleaf.db"

    # Original database connection
    connection = sqlite3.connect(test_db)

    # Create all database tables
    with open("database/schema.sql", "r") as file:
        connection.executescript(file.read())

    # Add discount column if not already present
    columns = [
        row[1] for row in connection.execute(
            "PRAGMA table_info(sales)"
        ).fetchall()
    ]

    if "discount" not in columns:
        connection.execute(
            "ALTER TABLE sales ADD COLUMN discount REAL DEFAULT 0"
        )

    # Create test users
    connection.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("admin", generate_password_hash("admin123"), "admin")
    )

    connection.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("cashier", generate_password_hash("cashier123"), "cashier")
    )

    connection.commit()
    connection.close()

    # Connect application routes to test database
    original_connect = sqlite3.connect

    def test_connect(*args, **kwargs):
        return original_connect(test_db, **kwargs)

    monkeypatch.setattr(app_module.sqlite3, "connect", test_connect)

    app_module.app.config["TESTING"] = True

    return app_module.app.test_client()




# Test 1: Login page should open successfully
def test_login_page(client):
    response = client.get("/login")

    assert response.status_code == 200


# Test 2: Dashboard should redirect unauthenticated users
def test_dashboard_redirect(client):
    response = client.get("/dashboard")

    assert response.status_code == 302
    assert "/login" in response.location



# Test 3: Admin login should work
def test_admin_login(client):
    response = client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Dashboard" in response.data


# Test 4: Invalid login should not work
def test_invalid_login(client):

    response = client.post("/login", data={
        "username": "admin",
        "password": "wrong123"
    }, follow_redirects=True)

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "user_id" not in session



    # Test 5: Admin should access product page
def test_admin_view_products(client):

    client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    })

    response = client.get("/view-products")

    assert response.status_code == 200


# Test 6: Cashier should not access product management
def test_cashier_view_products(client):

    client.post("/login", data={
        "username": "cashier",
        "password": "cashier123"
    })

    response = client.get("/view-products")

    assert response.status_code == 302
    assert "/dashboard" in response.location


    # Test 7: Admin should access low stock page
def test_admin_low_stock(client):

    client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    })

    response = client.get("/low-stock")

    assert response.status_code == 200


# Test 8: Admin should access expiry alert page
def test_admin_expiry_alert(client):

    client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    })

    response = client.get("/expiry-alert")

    assert response.status_code == 200

    # Test 9: Cashier should access billing page
def test_cashier_billing(client):

    client.post("/login", data={
        "username": "cashier",
        "password": "cashier123"
    })

    response = client.get("/billing")

    assert response.status_code == 200


# Test 10: Admin should access analytics page
def test_admin_analytics(client):

    client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    })

    response = client.get("/analytics")

    assert response.status_code == 200