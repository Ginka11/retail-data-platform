import psycopg2
from getpass import getpass
from contextlib import closing
import os

def connect_postgresql():
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=int(os.getenv("PGPORT", "5432")),
        database="retail_demo",
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD") or getpass("PostgreSQL password: "),
        connect_timeout=10
    )

def main():
    with closing(connect_postgresql()) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), current_user;")
            database, user = cursor.fetchone()

    print("PostgreSQL connection successful")
    print(f"Database: {database}")
    print(f"User: {user}")

if __name__ == "__main__":
    main()
