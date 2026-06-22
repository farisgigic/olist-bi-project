# Apache Superset Setup Guide (Local Install — No Docker)

## Step 1: Prerequisites

- Python 3.9 or 3.10 (Superset works best with these; 3.11+ may have issues)
- pip and virtualenv

Check your Python version:
```bash
python3 --version
```

## Step 2: Create a Virtual Environment

```bash
# Create a separate venv for Superset (to avoid dependency conflicts)
python3 -m venv ~/superset-venv
source ~/superset-venv/bin/activate
```

## Step 3: Install Superset

```bash
# Upgrade pip
pip3 install --upgrade pip setuptools wheel

# Install Superset
pip3 install apache-superset

# Install the PostgreSQL driver (needed for Supabase connection)
pip3 install psycopg2-binary
```

## Step 4: Set a Secret Key

Superset requires a secret key. Set it as an environment variable:

```bash
export SUPERSET_SECRET_KEY="fare-care-xzdfghjadskn/1"
```

To make this permanent, add it to your `~/.zshrc` or `~/.bashrc`:
```bash
echo 'export SUPERSET_SECRET_KEY="fare-care-xzdfghjadskn/1"' >> ~/.zshrc
source ~/.zshrc
```

## Step 5: Initialize Superset

```bash
# Initialize the database (SQLite by default, fine for local use)
superset db upgrade

# Create an admin user
superset fab create-admin \
  --username admin \
  --firstname Admin \
  --lastname User \
  --email admin@example.com \
  --password admin

# Load example data (optional, can skip)
# superset load_examples

# Initialize roles and permissions
superset init
```

## Step 6: Start Superset

```bash
# Make sure the venv is activated
source ~/superset-venv/bin/activate

# Start the development server
superset run -p 8088 --with-threads --reload
```

Open your browser: **http://localhost:8088**

Login with:
- **Username**: `admin`
- **Password**: `admin`

> **Tip**: Every time you want to start Superset, run:
> ```bash
> source ~/superset-venv/bin/activate
> export SUPERSET_SECRET_KEY="your-secret-key-change-this-to-something-random"
> superset run -p 8088 --with-threads --reload
> ```

## Step 3: Connect Supabase to Superset

1. In Superset, go to **Settings** (top right) → **Database Connections**
2. Click **+ Database**
3. Select **PostgreSQL**
4. Fill in the connection details:
   - **Host**: `db.YOUR_PROJECT_REF.supabase.co`
   - **Port**: `5432`
   - **Database**: `postgres`
   - **Username**: `postgres`
   - **Password**: Your Supabase DB password
   - **Display Name**: `Olist E-Commerce DW`

5. Click **Test Connection** — should show "Connection looks good!"
6. Click **Connect**

### Alternative: SQLAlchemy URI

If prompted for a SQLAlchemy URI instead:
```
postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
```

## Step 4: Create Datasets

1. Go to **Datasets** tab (top menu)
2. Click **+ Dataset**
3. Select database: `Olist E-Commerce DW`
4. Select schema: `public`
5. Add each table as a dataset:
   - `fact_order_items`
   - `dim_customer`
   - `dim_product`
   - `dim_seller`
   - `dim_date`
   - `dim_order`
   - `dim_payment_type`

## Step 5: Define Metrics

Go to each dataset and add these **Saved Metrics**:

### On `fact_order_items`:
| Metric Name | Expression |
|-------------|-----------|
| Total Revenue | `SUM(total_amount)` |
| Avg Order Value | `AVG(total_amount)` |
| Total Orders | `COUNT(DISTINCT order_key)` |
| Avg Review Score | `AVG(review_score)` |
| Total Freight | `SUM(freight_value)` |

## Step 6: Build Dashboards

### Dashboard 1: Executive Overview
Create these charts:
1. **KPI Cards**: Total Revenue, Total Orders, Avg Review Score
2. **Line Chart**: Monthly Revenue Trend (use SQL Lab with golden query GQ1)
3. **Pie Chart**: Revenue by Payment Type (GQ5)
4. **Bar Chart**: Top 10 Categories by Revenue (GQ2)

### Dashboard 2: Operational Details
1. **Bar Chart**: Customer Distribution by State (GQ3)
2. **Table**: Avg Delivery Time by State (GQ4)
3. **Bar Chart**: Late Delivery Rate by Category (GQ8)
4. **Bar Chart**: Top 10 Sellers (GQ6)

### Dashboard 3: Customer Insights
1. **Bar Chart**: Review Score Distribution (GQ9)
2. **Line Chart**: Monthly Revenue Growth Rate (GQ7)
3. **Grouped Bar**: Weekend vs Weekday Sales (GQ10)
4. **Treemap**: Product Category Distribution

### How to Create Charts from SQL Lab

1. Go to **SQL Lab** → **SQL Editor**
2. Select database: `Olist E-Commerce DW`
3. Paste a golden query (from `sql/02_golden_queries.sql`)
4. Click **Run**
5. Click **Create Chart** (top-right of results)
6. Choose the visualization type
7. Configure axes and metrics
8. Click **Save** → Add to the appropriate dashboard

## Step 7: Verify Everything

- Each dashboard should have at least 3-4 charts
- All charts should render without errors
- Data should match the golden query results
