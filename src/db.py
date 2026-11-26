import os
import psycopg2
from psycopg2 import sql

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "employees"),
        user=os.getenv("DB_USER", "employees_user"),
        password=os.getenv("DB_PASSWORD", "employees_pass"),
    )

def healthcheck() -> bool:
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                return cur.fetchone()[0] == 1
    except Exception:
        return False