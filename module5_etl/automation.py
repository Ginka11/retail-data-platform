"""Load an append-only projection of MySQL sales into PostgreSQL."""

from contextlib import closing


def get_last_rowid(target):
    with target.cursor() as cursor:
        cursor.execute("SELECT COALESCE(MAX(rowid), 0) FROM public.sales_data")
        return cursor.fetchone()[0]


def get_latest_records(source, after_id, batch_size=1000):
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    with closing(source.cursor()) as cursor:
        cursor.execute("""
            SELECT rowid, product_id, customer_id, quantity
            FROM sales_data
            WHERE rowid > %s
            ORDER BY rowid
            LIMIT %s
        """, (after_id, batch_size))
        return cursor.fetchall()


def insert_records(target, records):
    if not records:
        return 0
    with target.cursor() as cursor:
        cursor.executemany("""
            INSERT INTO public.sales_data (rowid, product_id, customer_id, quantity)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (rowid) DO NOTHING
        """, records)
        return cursor.rowcount


def synchronize(source, target, batch_size=1000):
    """The caller controls the transaction. Keys must be positive and increasing."""
    watermark = get_last_rowid(target)
    inserted = 0
    while rows := get_latest_records(source, watermark, batch_size):
        inserted += insert_records(target, rows)
        watermark = rows[-1][0]
    return inserted


if __name__ == "__main__":
    from mysqlconnect import connect_mysql
    from postgresqlconnect import connect_postgresql

    with closing(connect_postgresql()) as pg, closing(connect_mysql()) as mysql:
        with pg:
            inserted = synchronize(mysql, pg)
            last_id = get_last_rowid(pg)
        print(f"Rows inserted = {inserted}, last row ID = {last_id}")
