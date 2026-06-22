-- ============================================================
-- Olist E-Commerce Data Warehouse - Star Schema
-- Target: Supabase PostgreSQL
-- ============================================================

-- Drop existing tables (in correct order due to FK constraints)
DROP TABLE IF EXISTS fact_order_items CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_seller CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_order CASCADE;
DROP TABLE IF EXISTS dim_payment_type CASCADE;

-- ============================================================
-- DIMENSION TABLES
-- ============================================================

-- Dim: Customer
CREATE TABLE dim_customer (
    customer_key SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) UNIQUE NOT NULL,
    customer_unique_id VARCHAR(50),
    customer_city VARCHAR(100),
    customer_state VARCHAR(5),
    customer_zip_code_prefix VARCHAR(10)
);

-- Dim: Product
CREATE TABLE dim_product (
    product_key SERIAL PRIMARY KEY,
    product_id VARCHAR(50) UNIQUE NOT NULL,
    product_category_name VARCHAR(100),
    product_category_name_english VARCHAR(100),
    product_weight_g NUMERIC,
    product_length_cm NUMERIC,
    product_height_cm NUMERIC,
    product_width_cm NUMERIC,
    product_photos_qty INTEGER
);

-- Dim: Seller
CREATE TABLE dim_seller (
    seller_key SERIAL PRIMARY KEY,
    seller_id VARCHAR(50) UNIQUE NOT NULL,
    seller_city VARCHAR(100),
    seller_state VARCHAR(5),
    seller_zip_code_prefix VARCHAR(10)
);

-- Dim: Date (one row per calendar date)
CREATE TABLE dim_date (
    date_key SERIAL PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    month_name VARCHAR(20),
    day INTEGER,
    day_of_week INTEGER,
    weekday_name VARCHAR(20),
    is_weekend BOOLEAN
);

-- Dim: Order (order-level attributes)
CREATE TABLE dim_order (
    order_key SERIAL PRIMARY KEY,
    order_id VARCHAR(50) UNIQUE NOT NULL,
    order_status VARCHAR(30),
    order_purchase_timestamp TIMESTAMP,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP,
    delivery_days INTEGER,
    estimated_delivery_days INTEGER,
    is_late_delivery BOOLEAN
);

-- Dim: Payment Type
CREATE TABLE dim_payment_type (
    payment_type_key SERIAL PRIMARY KEY,
    payment_type VARCHAR(30) UNIQUE NOT NULL
);

-- ============================================================
-- FACT TABLE
-- ============================================================

-- Fact: Order Items (grain = one order item)
CREATE TABLE fact_order_items (
    fact_key SERIAL PRIMARY KEY,
    order_key INTEGER REFERENCES dim_order(order_key),
    product_key INTEGER REFERENCES dim_product(product_key),
    customer_key INTEGER REFERENCES dim_customer(customer_key),
    seller_key INTEGER REFERENCES dim_seller(seller_key),
    date_key INTEGER REFERENCES dim_date(date_key),
    payment_type_key INTEGER REFERENCES dim_payment_type(payment_type_key),
    order_item_id INTEGER,
    price NUMERIC(10, 2),
    freight_value NUMERIC(10, 2),
    total_amount NUMERIC(10, 2),
    payment_value NUMERIC(10, 2),
    payment_installments INTEGER,
    review_score INTEGER,
    CONSTRAINT unique_order_item UNIQUE (order_key, order_item_id)
);

-- ============================================================
-- INDEXES for query performance
-- ============================================================
CREATE INDEX idx_fact_order_key ON fact_order_items(order_key);
CREATE INDEX idx_fact_product_key ON fact_order_items(product_key);
CREATE INDEX idx_fact_customer_key ON fact_order_items(customer_key);
CREATE INDEX idx_fact_seller_key ON fact_order_items(seller_key);
CREATE INDEX idx_fact_date_key ON fact_order_items(date_key);
CREATE INDEX idx_dim_date_year_month ON dim_date(year, month);
CREATE INDEX idx_dim_order_status ON dim_order(order_status);
CREATE INDEX idx_dim_product_category ON dim_product(product_category_name_english);
CREATE INDEX idx_dim_customer_state ON dim_customer(customer_state);
CREATE INDEX idx_dim_seller_state ON dim_seller(seller_state);
