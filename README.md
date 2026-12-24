# GreenLeaf Grocers
## Inventory & Sales Management System with Analytics Dashboard

### Project Overview
GreenLeaf Grocers is a web-based Inventory and Sales Management System developed using Python and Flask. It helps manage grocery products, suppliers, sales transactions, billing, and business analytics.

### Technologies Used
- Python
- Flask
- SQLite
- Pandas
- Plotly
- HTML
- CSS
- Pytest

### Main Features
- Admin and Cashier login system
- Role-based access control
- Product management (Add, View, Edit, Delete)
- Supplier management
- Product search
- Low-stock alerts
- Expiry-date alerts
- Billing system with multiple products
- Discount management
- Automatic stock deduction after sales
- Sales history and printable bills
- CSV import and export
- Business analytics dashboard
- Daily and monthly sales analysis
- Top-selling products analysis
- Category-wise sales analysis
- Slow-moving products analysis
- Date-range filtering
- Automated testing using Pytest

### Project Structure
```text
GreenLeaf_Grocers/
│
├── app.py
├── database/
├── models/
├── routes/
├── utils/
├── templates/
├── static/
├── data/
├── reports/
├── tests/
├── requirements.txt
└── README.md
```

### Installation and Setup

1. Clone or download the project.
2. Open the project folder in VS Code.
3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment:

```bash
venv\Scripts\activate
```

5. Install required libraries:

```bash
pip install -r requirements.txt
```

6. Create the database:

```bash
python database/db.py
```

7. Run the application:

```bash
python app.py
```

8. Open the browser:

```text
http://127.0.0.1:5000
```

### Sample Login Credentials

**Admin**
- Username: admin
- Password: admin123

**Cashier**
- Username: cashier
- Password: cashier123

### Automated Testing

Run the following command:

```bash
python -m pytest -v
```

Current test results: **10 tests passed successfully.**

### Project Purpose
This project demonstrates practical implementation of Python web development, database management, inventory control, sales processing, data analysis, and automated testing.