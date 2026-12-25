-- PostgreSQL star schema. Each order in this sample has one line item.
BEGIN;
CREATE SCHEMA softcart;

CREATE TABLE softcart.dim_date (
    date_id INTEGER PRIMARY KEY,
    calendar_date DATE UNIQUE NOT NULL,
    sale_year INTEGER GENERATED ALWAYS AS (EXTRACT(YEAR FROM calendar_date)::int) STORED
);
CREATE TABLE softcart.dim_category (
    category_id INTEGER PRIMARY KEY,
    category TEXT NOT NULL UNIQUE
);
CREATE TABLE softcart.dim_item (
    item_id INTEGER PRIMARY KEY,
    item_name TEXT NOT NULL
);
CREATE TABLE softcart.dim_country (
    country_id INTEGER PRIMARY KEY,
    country TEXT NOT NULL UNIQUE
);
CREATE TABLE softcart.fact_sales (
    order_id BIGINT PRIMARY KEY,
    date_id INTEGER NOT NULL REFERENCES softcart.dim_date,
    category_id INTEGER NOT NULL REFERENCES softcart.dim_category,
    item_id INTEGER NOT NULL REFERENCES softcart.dim_item,
    country_id INTEGER NOT NULL REFERENCES softcart.dim_country,
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0),
    quantity INTEGER NOT NULL CHECK (quantity > 0)
);

INSERT INTO softcart.dim_date VALUES (1, '2024-01-03'), (2, '2024-03-04'), (3, '2025-01-08');
INSERT INTO softcart.dim_category VALUES (1, 'Accessories'), (2, 'Phones');
INSERT INTO softcart.dim_item VALUES (10, 'Cable'), (12, 'Pulse'), (14, 'Arc');
INSERT INTO softcart.dim_country VALUES (1, 'Azerbaijan'), (2, 'Germany');
INSERT INTO softcart.fact_sales VALUES
    (1, 1, 1, 10, 1, 19.90, 3),
    (2, 1, 2, 12, 2, 45.00, 2),
    (3, 2, 2, 14, 1, 82.00, 1),
    (4, 3, 1, 10, 2, 19.90, 1);

CREATE VIEW softcart.orders AS
SELECT f.order_id, d.sale_year, c.country, k.category, i.item_name,
       f.quantity * f.unit_price AS revenue
FROM softcart.fact_sales AS f
JOIN softcart.dim_date AS d USING (date_id)
JOIN softcart.dim_category AS k USING (category_id)
JOIN softcart.dim_item AS i USING (item_id)
JOIN softcart.dim_country AS c USING (country_id);

CREATE MATERIALIZED VIEW softcart.country_totals AS
SELECT country, SUM(revenue) AS revenue
FROM softcart.orders
GROUP BY country;
COMMIT;
