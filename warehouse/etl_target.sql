-- Run only in the fresh PostgreSQL demo database.
CREATE TABLE public.sales_data (
    rowid BIGINT PRIMARY KEY,
    product_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0)
);
