-- MySQL 8. Use a fresh demo database. All values below are fictional.
CREATE DATABASE retail_demo;
USE retail_demo;

CREATE TABLE sales_data (
    rowid BIGINT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    customer_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    quantity INT NOT NULL CHECK (quantity > 0),
    sold_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX sales_by_time (sold_at)
);

INSERT INTO sales_data (product_id, customer_id, price, quantity, sold_at)
VALUES (10, 100, 19.90, 3, '2024-01-03 08:00:00'),
       (12, 101, 45.00, 2, '2024-01-03 09:15:00'),
       (14, 102, 82.00, 1, '2024-03-04 11:25:00');
