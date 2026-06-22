"""
ETL Process for Olist E-Commerce Dataset
Loads CSV files into Supabase PostgreSQL star schema.
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os
import logging
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def get_connection():
    return psycopg2.connect(
        host=os.getenv("SUPABASE_HOST"),
        port=os.getenv("SUPABASE_PORT", "5432"),
        database=os.getenv("SUPABASE_DATABASE", "postgres"),
        user=os.getenv("SUPABASE_USER", "postgres"),
        password=os.getenv("SUPABASE_PASSWORD"),
    )


def to_python(val):
    """Convert numpy/pandas types to native Python types for psycopg2."""
    try:
        if val is None or pd.isna(val):
            return None
    except (ValueError, TypeError):
        pass
    if hasattr(val, 'item'):  # numpy scalar
        return val.item()
    if isinstance(val, pd.Timestamp):
        return val.to_pydatetime()
    return val


def sanitize_rows(data):
    """Convert all values in a list of rows to native Python types."""
    return [[to_python(v) for v in row] for row in data]


def insert_batches(cur, query, data, batch_size=1000, table_name=""):
    data = sanitize_rows(data)
    total = len(data)
    if total == 0:
        logging.info(f"No data to insert into {table_name}.")
        return
    for i in range(0, total, batch_size):
        batch = data[i : i + batch_size]
        execute_values(cur, query, batch)
        logging.info(f"Inserted {min(i + batch_size, total)}/{total} rows into {table_name}")


def load_csv(filename):
    filepath = DATA_DIR / filename
    logging.info(f"Loading {filepath}")
    return pd.read_csv(filepath)


def run_etl():
    logging.info("Starting Olist ETL process...")

    # Load source CSVs
    customers = load_csv("olist_customers_dataset.csv")
    orders = load_csv("olist_orders_dataset.csv")
    order_items = load_csv("olist_order_items_dataset.csv")
    order_payments = load_csv("olist_order_payments_dataset.csv")
    order_reviews = load_csv("olist_order_reviews_dataset.csv")
    products = load_csv("olist_products_dataset.csv")
    sellers = load_csv("olist_sellers_dataset.csv")
    category_translation = load_csv("product_category_name_translation.csv")

    # Merge product with english category names
    products = products.merge(category_translation, on="product_category_name", how="left")

    # Convert zip code columns to strings (pandas reads them as int64)
    customers["customer_zip_code_prefix"] = customers["customer_zip_code_prefix"].astype(str)
    sellers["seller_zip_code_prefix"] = sellers["seller_zip_code_prefix"].astype(str)

    # Parse order timestamps
    ts_cols = [
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in ts_cols:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    # Calculate delivery metrics
    orders["delivery_days"] = (
        orders["order_delivered_customer_date"] - orders["order_purchase_timestamp"]
    ).dt.days
    orders["estimated_delivery_days"] = (
        orders["order_estimated_delivery_date"] - orders["order_purchase_timestamp"]
    ).dt.days
    orders["is_late_delivery"] = (
        orders["order_delivered_customer_date"] > orders["order_estimated_delivery_date"]
    )

    # Generate dim_date from all purchase dates
    purchase_dates = orders["order_purchase_timestamp"].dropna().dt.date.unique()
    date_records = []
    for d in sorted(purchase_dates):
        dt = pd.Timestamp(d)
        date_records.append((
            d,
            dt.year,
            dt.quarter,
            dt.month,
            dt.strftime("%B"),
            dt.day,
            dt.dayofweek,
            dt.strftime("%A"),
            dt.dayofweek >= 5,
        ))

    # Aggregate payments per order (take first payment type, sum value, avg installments)
    payments_agg = order_payments.groupby("order_id").agg(
        payment_type=("payment_type", "first"),
        payment_value=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
    ).reset_index()

    # Aggregate reviews per order (take average score)
    reviews_agg = order_reviews.groupby("order_id").agg(
        review_score=("review_score", "mean"),
    ).reset_index()
    reviews_agg["review_score"] = reviews_agg["review_score"].round().astype(int)

    # Get unique payment types
    payment_types = order_payments["payment_type"].dropna().unique().tolist()

    conn = get_connection()
    cur = conn.cursor()

    try:
        # Clean slate: truncate all tables (fact first due to FKs)
        logging.info("Truncating existing tables...")
        cur.execute("TRUNCATE fact_order_items, dim_customer, dim_product, dim_seller, dim_date, dim_order, dim_payment_type CASCADE")
        conn.commit()

        # -- dim_customer --
        cust_data = customers[
            ["customer_id", "customer_unique_id", "customer_city", "customer_state", "customer_zip_code_prefix"]
        ].drop_duplicates(subset=["customer_id"]).values.tolist()

        insert_batches(cur, """
            INSERT INTO dim_customer (customer_id, customer_unique_id, customer_city, customer_state, customer_zip_code_prefix)
            VALUES %s ON CONFLICT (customer_id) DO NOTHING
        """, cust_data, table_name="dim_customer")

        # -- dim_product --
        prod_cols = [
            "product_id", "product_category_name", "product_category_name_english",
            "product_weight_g", "product_length_cm", "product_height_cm",
            "product_width_cm", "product_photos_qty",
        ]
        prod_data = products[prod_cols].drop_duplicates(subset=["product_id"])
        prod_data = prod_data.where(pd.notnull(prod_data), None)
        insert_batches(cur, """
            INSERT INTO dim_product (product_id, product_category_name, product_category_name_english,
                                     product_weight_g, product_length_cm, product_height_cm,
                                     product_width_cm, product_photos_qty)
            VALUES %s ON CONFLICT (product_id) DO NOTHING
        """, prod_data.values.tolist(), table_name="dim_product")

        # -- dim_seller --
        seller_data = sellers[
            ["seller_id", "seller_city", "seller_state", "seller_zip_code_prefix"]
        ].drop_duplicates(subset=["seller_id"]).values.tolist()
        insert_batches(cur, """
            INSERT INTO dim_seller (seller_id, seller_city, seller_state, seller_zip_code_prefix)
            VALUES %s ON CONFLICT (seller_id) DO NOTHING
        """, seller_data, table_name="dim_seller")

        # -- dim_date --
        insert_batches(cur, """
            INSERT INTO dim_date (full_date, year, quarter, month, month_name, day, day_of_week, weekday_name, is_weekend)
            VALUES %s ON CONFLICT (full_date) DO NOTHING
        """, date_records, table_name="dim_date")

        # -- dim_order --
        order_cols = [
            "order_id", "order_status", "order_purchase_timestamp",
            "order_approved_at", "order_delivered_carrier_date",
            "order_delivered_customer_date", "order_estimated_delivery_date",
            "delivery_days", "estimated_delivery_days", "is_late_delivery",
        ]
        order_data = orders[order_cols].drop_duplicates(subset=["order_id"])
        order_data = order_data.where(pd.notnull(order_data), None)
        insert_batches(cur, """
            INSERT INTO dim_order (order_id, order_status, order_purchase_timestamp,
                                   order_approved_at, order_delivered_carrier_date,
                                   order_delivered_customer_date, order_estimated_delivery_date,
                                   delivery_days, estimated_delivery_days, is_late_delivery)
            VALUES %s ON CONFLICT (order_id) DO NOTHING
        """, order_data.values.tolist(), table_name="dim_order")

        # -- dim_payment_type --
        pt_data = [(pt,) for pt in payment_types]
        insert_batches(cur, """
            INSERT INTO dim_payment_type (payment_type)
            VALUES %s ON CONFLICT (payment_type) DO NOTHING
        """, pt_data, table_name="dim_payment_type")

        conn.commit()
        logging.info("All dimension tables loaded. Now building fact table...")

        # Fetch surrogate key maps
        cur.execute("SELECT order_key, order_id FROM dim_order")
        order_map = {row[1]: row[0] for row in cur.fetchall()}

        cur.execute("SELECT product_key, product_id FROM dim_product")
        prod_map = {row[1]: row[0] for row in cur.fetchall()}

        cur.execute("SELECT customer_key, customer_id FROM dim_customer")
        cust_map = {row[1]: row[0] for row in cur.fetchall()}

        cur.execute("SELECT seller_key, seller_id FROM dim_seller")
        seller_map = {row[1]: row[0] for row in cur.fetchall()}

        cur.execute("SELECT date_key, full_date FROM dim_date")
        date_map = {row[1]: row[0] for row in cur.fetchall()}

        cur.execute("SELECT payment_type_key, payment_type FROM dim_payment_type")
        pt_map = {row[1]: row[0] for row in cur.fetchall()}

        # Build order -> customer mapping
        order_customer = orders.set_index("order_id")["customer_id"].to_dict()
        # Build order -> purchase date mapping
        order_date = orders.set_index("order_id")["order_purchase_timestamp"].apply(
            lambda x: x.date() if pd.notnull(x) else None
        ).to_dict()
        # Build order -> payment info mapping
        pay_info = payments_agg.set_index("order_id").to_dict("index")
        # Build order -> review mapping
        rev_info = reviews_agg.set_index("order_id")["review_score"].to_dict()

        # Build fact rows
        fact_data = []
        for _, row in order_items.iterrows():
            oid = row["order_id"]
            ok = order_map.get(oid)
            pk = prod_map.get(row["product_id"])
            cid = order_customer.get(oid)
            ck = cust_map.get(cid) if cid else None
            sk = seller_map.get(row["seller_id"])
            pdate = order_date.get(oid)
            dk = date_map.get(pdate) if pdate else None

            pay = pay_info.get(oid, {})
            ptk = pt_map.get(pay.get("payment_type"))
            pv = pay.get("payment_value")
            pi = pay.get("payment_installments")
            rs = rev_info.get(oid)

            price = float(row["price"]) if pd.notnull(row["price"]) else 0
            freight = float(row["freight_value"]) if pd.notnull(row["freight_value"]) else 0
            total = round(price + freight, 2)

            fact_data.append((
                ok, pk, ck, sk, dk, ptk,
                int(row["order_item_id"]),
                price, freight, total,
                float(pv) if pv and pd.notnull(pv) else None,
                int(pi) if pi and pd.notnull(pi) else None,
                int(rs) if rs and pd.notnull(rs) else None,
            ))

        logging.info(f"Total fact rows to insert: {len(fact_data)}")
        insert_batches(cur, """
            INSERT INTO fact_order_items (order_key, product_key, customer_key, seller_key,
                                          date_key, payment_type_key, order_item_id,
                                          price, freight_value, total_amount,
                                          payment_value, payment_installments, review_score)
            VALUES %s ON CONFLICT ON CONSTRAINT unique_order_item DO NOTHING
        """, fact_data, table_name="fact_order_items")

        conn.commit()
        logging.info("ETL process completed successfully!")

    except Exception as e:
        conn.rollback()
        logging.error(f"ETL failed: {e}")
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    run_etl()
