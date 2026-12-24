
from postgres_db import get_db_connection
import os

# PostgreSQL schema file ka path
schema_path = os.path.join(
    os.path.dirname(__file__),
    "postgres_schema.sql"
)

# Schema file read karo
with open(schema_path, "r") as file:
    schema = file.read()

# Neon PostgreSQL se connect karo
connection = get_db_connection()

try:
    cursor = connection.cursor()

    # Saare tables create karo
    cursor.execute(schema)

    connection.commit()

    print("PostgreSQL tables created successfully!")

except Exception as e:
    connection.rollback()
    print("Database error:", e)

finally:
    connection.close()
