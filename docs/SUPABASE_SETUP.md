# Supabase Setup Guide

## Step 1: Create a Supabase Account

1. Go to **https://supabase.com** and click **Start your project**
2. Sign up with your GitHub account (recommended) or email
3. Once logged in, you'll land on the Supabase Dashboard

## Step 2: Create a New Project

1. Click **New Project**
2. Fill in the details:
   - **Name**: `olist-ecommerce-dw`
   - **Database Password**: Choose a strong password — **SAVE THIS, you'll need it**
   - **Region**: Choose the closest region to you (e.g., `EU West` for Europe)
   - **Pricing Plan**: Free tier is sufficient
3. Click **Create new project**
4. Wait 1-2 minutes for the project to provision

## Step 3: Get Your Connection Details

1. In the Supabase Dashboard, go to **Project Settings** (gear icon, bottom-left)
2. Click **Database** in the left sidebar
3. Under **Connection string** section, find:
   - **Host**: `db.XXXXXXXXXXXX.supabase.co`
   - **Port**: `5432` (use the standard port for direct connection)
   - **Database name**: `postgres`
   - **User**: `postgres`
   - **Password**: The password you set when creating the project

4. Go to **API** section (left sidebar) to find:
   - **Project URL**: `https://XXXXXXXXXXXX.supabase.co`
   - **anon public key**: Your `SUPABASE_ANON_KEY`

## Step 4: Configure Your .env File

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```env
SUPABASE_HOST=db.YOUR_PROJECT_REF.supabase.co
SUPABASE_PORT=5432
SUPABASE_DATABASE=postgres
SUPABASE_USER=postgres
SUPABASE_PASSWORD=YOUR_DB_PASSWORD
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_ANON_KEY=YOUR_ANON_KEY
OPENAI_API_KEY=YOUR_OPENAI_KEY
```

## Step 5: Create the Schema

### Option A: Via Supabase SQL Editor (Recommended)

1. In the Dashboard, go to **SQL Editor** (left sidebar)
2. Click **New query**
3. Open `sql/01_create_schema.sql` from this project
4. Copy-paste the entire content into the SQL Editor
5. Click **Run** (or press Cmd+Enter / Ctrl+Enter)
6. You should see: "Success. No rows returned" — this means all tables were created

### Option B: Via psql CLI

```bash
psql "postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres" \
  -f sql/01_create_schema.sql
```

## Step 6: Verify Tables

In the SQL Editor, run:

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
```

You should see:
- dim_customer
- dim_date
- dim_order
- dim_payment_type
- dim_product
- dim_seller
- fact_order_items

## Step 7: Download the Dataset & Run ETL

1. Download the Olist dataset from:
   **https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce**

2. Extract the ZIP file and place all CSV files in the `data/` folder:
   ```
   olist-bi-project/
     data/
       olist_customers_dataset.csv
       olist_orders_dataset.csv
       olist_order_items_dataset.csv
       olist_order_payments_dataset.csv
       olist_order_reviews_dataset.csv
       olist_products_dataset.csv
       olist_sellers_dataset.csv
       product_category_name_translation.csv
   ```

3. Install dependencies and run ETL:
   ```bash
   pip install -r requirements.txt
   python etl/etl_process.py
   ```

4. Verify data loaded by running in SQL Editor:
   ```sql
   SELECT 'dim_customer' AS tbl, COUNT(*) FROM dim_customer
   UNION ALL SELECT 'dim_product', COUNT(*) FROM dim_product
   UNION ALL SELECT 'dim_seller', COUNT(*) FROM dim_seller
   UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date
   UNION ALL SELECT 'dim_order', COUNT(*) FROM dim_order
   UNION ALL SELECT 'dim_payment_type', COUNT(*) FROM dim_payment_type
   UNION ALL SELECT 'fact_order_items', COUNT(*) FROM fact_order_items;
   ```

## Expected Row Counts (approximate)

| Table | Rows |
|-------|------|
| dim_customer | ~99,441 |
| dim_product | ~32,951 |
| dim_seller | ~3,095 |
| dim_date | ~731 |
| dim_order | ~99,441 |
| dim_payment_type | ~5 |
| fact_order_items | ~112,650 |
