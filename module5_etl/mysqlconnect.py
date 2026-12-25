import mysql.connector
from getpass import getpass
from contextlib import closing
import os

def connect_mysql():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database="retail_demo",
        user=os.getenv("MYSQL_USER", "etl_user"),
        password=os.getenv("MYSQL_PASSWORD") or getpass("MySQL password: "),
        connection_timeout=10
    )

def main():
    with closing(connect_mysql()) as connection:
        with closing(connection.cursor()) as cursor:
            cursor.execute("""
                SELECT COUNT(*), MIN(rowid), MAX(rowid)
                FROM sales_data
            """)
            total, first_id, last_id = cursor.fetchone()

    print("MySQL connection successful")
    print("Source: retail_demo.sales_data")
    print(f"Total records: {total}")
    print(f"First rowid: {first_id}")
    print(f"Last rowid: {last_id}")

if __name__ == "__main__":
    main()
