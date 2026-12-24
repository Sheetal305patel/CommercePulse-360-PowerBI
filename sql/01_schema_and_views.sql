-- =====================================================================
-- CommercePulse 360 | MySQL Schema & Power BI Staging Views
-- Purpose: Load Source 1 (MySQL CSV seeds) into structured tables and
-- expose clean, query-foldable views for Power Query / Power BI import.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS commercepulse_dw;
USE commercepulse_dw;

-- 1. Dimension / Master Tables
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS channels;

CREATE TABLE channels (
    channel_id     INT PRIMARY KEY,
    channel_name   VARCHAR(50) NOT NULL,
    channel_group  VARCHAR(30) NOT NULL
);

CREATE TABLE products (
    product_id     VARCHAR(20) PRIMARY KEY,
    product_name   VARCHAR(100) NOT NULL,
    category       VARCHAR(50) NOT NULL,
    sub_category   VARCHAR(50) NOT NULL,
    unit_price     DECIMAL(12,2) NOT NULL,
    unit_cost      DECIMAL(12,2) NOT NULL,
    weight_kg      DECIMAL(6,2) NOT NULL
);

CREATE TABLE customers (
    customer_id    VARCHAR(20) PRIMARY KEY,
    segment        VARCHAR(30) NOT NULL,
    state          VARCHAR(80) NOT NULL,
    city           VARCHAR(80) NOT NULL,
    signup_date    DATE NOT NULL
);

-- Raw orders staging table intentionally has NO primary key yet
-- because raw orders.csv contains ~60 injected duplicate rows for DQ demos.
CREATE TABLE orders (
    order_id        VARCHAR(20) NOT NULL,
    order_date      DATE NOT NULL,
    ship_date       DATE NULL,
    customer_id     VARCHAR(20) NOT NULL,
    channel_id      INT NOT NULL,
    order_status    VARCHAR(40) NOT NULL,
    payment_method  VARCHAR(40) NOT NULL,
    INDEX idx_orders_date (order_date),
    INDEX idx_orders_cust (customer_id)
);

CREATE TABLE order_items (
    order_id         VARCHAR(20) NOT NULL,
    order_item_seq   INT NOT NULL,
    product_id       VARCHAR(20) NOT NULL,
    quantity         INT NOT NULL,
    unit_price       DECIMAL(12,2) NOT NULL,
    unit_cost        DECIMAL(12,2) NOT NULL,
    gross_sales      DECIMAL(12,2) NOT NULL,
    discount_amount  DECIMAL(12,2) NOT NULL,
    net_sales        DECIMAL(12,2) NOT NULL,
    cogs             DECIMAL(12,2) NOT NULL,
    freight_cost     DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (order_id, order_item_seq),
    INDEX idx_items_product (product_id)
);

-- =====================================================================
-- 2. Loading Notes (run after enabling local_infile if using CLI)
-- Alternatively use MySQL Workbench -> Table Data Import Wizard.
-- =====================================================================
-- LOAD DATA LOCAL INFILE 'data/source_mysql/channels.csv'
--   INTO TABLE channels FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;
-- LOAD DATA LOCAL INFILE 'data/source_mysql/products.csv'
--   INTO TABLE products FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;
-- LOAD DATA LOCAL INFILE 'data/source_mysql/customers.csv'
--   INTO TABLE customers FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;
-- LOAD DATA LOCAL INFILE 'data/source_mysql/orders.csv'
--   INTO TABLE orders FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS
--   (order_id, order_date, @ship_date, customer_id, channel_id, order_status, payment_method)
--   SET ship_date = NULLIF(TRIM(@ship_date), '');
-- LOAD DATA LOCAL INFILE 'data/source_mysql/order_items.csv'
--   INTO TABLE order_items FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;

-- =====================================================================
-- 3. Clean Staging Views (Pushing cleaning upstream preserves Query Folding)
-- =====================================================================

CREATE OR REPLACE VIEW vw_stg_customers AS
SELECT
    TRIM(customer_id) AS customer_id,
    TRIM(segment)     AS segment,
    TRIM(state)       AS state_raw,
    TRIM(city)        AS city_raw,
    signup_date
FROM customers;

CREATE OR REPLACE VIEW vw_stg_products AS
SELECT
    TRIM(product_id)   AS product_id,
    TRIM(product_name) AS product_name,
    TRIM(category)     AS category,
    TRIM(sub_category) AS sub_category,
    unit_price,
    unit_cost,
    weight_kg
FROM products;

CREATE OR REPLACE VIEW vw_stg_orders_dedup AS
SELECT
    order_id,
    order_date,
    ship_date,
    customer_id,
    channel_id,
    CONCAT(UPPER(LEFT(TRIM(order_status), 1)), LOWER(SUBSTRING(TRIM(order_status), 2))) AS order_status,
    TRIM(payment_method) AS payment_method
FROM (
    SELECT
        o.*,
        ROW_NUMBER() OVER (PARTITION BY o.order_id ORDER BY o.order_date ASC) AS rn
    FROM orders o
) t
WHERE t.rn = 1;

CREATE OR REPLACE VIEW vw_stg_order_items AS
SELECT
    oi.order_id,
    oi.order_item_seq,
    oi.product_id,
    oi.quantity,
    oi.unit_price,
    oi.unit_cost,
    oi.gross_sales,
    oi.discount_amount,
    oi.net_sales,
    oi.cogs,
    oi.freight_cost
FROM order_items oi;

CREATE OR REPLACE VIEW vw_stg_channels AS
SELECT channel_id, channel_name, channel_group
FROM channels;
