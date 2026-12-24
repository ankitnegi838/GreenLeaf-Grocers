
import os
import psycopg2
from psycopg2.extras import RealDictCursor


def get_db_connection():

    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL environment variable not found!")

    connection = psycopg2.connect(
        database_url,
        cursor_factory=RealDictCursor
    )

    return connection
