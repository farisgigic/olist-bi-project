# Olist E-Commerce Business Intelligence Agent

IT 501 Business Intelligence — Final Exam Project

## Overview

AI-powered Business Intelligence agent for the Olist Brazilian E-Commerce dataset. The system translates natural language questions into SQL queries, executes them against a Supabase PostgreSQL data warehouse (star schema), and visualizes results through Apache Superset dashboards.

## Architecture

```
Kaggle CSV Data ──→ ETL (Python/Pandas) ──→ Supabase PostgreSQL (Star Schema)
                                                      │
                                              MCP Server (stdio)
                                                      │
                                              BI Agent (Groq Llama 3.3 70B)
                                                      │
                                              Natural Language Q&A

Supabase PostgreSQL ──→ Apache Superset ──→ 3 Dashboards
```

## Star Schema Design

**Fact Table:**
- `fact_order_items` — grain: one order item per row (112K+ rows)

**Dimension Tables:**
- `dim_customer` — customer demographics and location
- `dim_product` — product attributes and categories
- `dim_seller` — seller information and location
- `dim_date` — calendar date dimensions
- `dim_order` — order status, timestamps, delivery metrics
- `dim_payment_type` — payment method types

## Project Structure

```
olist-bi-project/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── sql/
│   ├── 01_create_schema.sql       # Star schema DDL
│   └── 02_golden_queries.sql      # 10 evaluation queries
├── etl/
│   └── etl_process.py             # CSV → Supabase ETL pipeline
├── mcp_server/
│   ├── mcp_server.py              # MCP server (schema + query tools)
│   └── config.json                # MCP configuration
├── agent/
│   ├── bi_agent.py                # BI Agent with Groq/Llama function calling
│   └── system_prompt.txt          # System instructions for SQL generation
├── data/                          # CSV files (not tracked in git)
└── docs/
    ├── SUPABASE_SETUP.md          # Step-by-step Supabase guide
    ├── SUPERSET_SETUP.md          # Step-by-step Superset guide
    └── presentation_outline.md    # Final presentation structure
```

## Quick Start

### 1. Setup Environment
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
cp .env.example .env      # Edit with your credentials
```

### 2. Setup Supabase
Follow the detailed guide in [docs/SUPABASE_SETUP.md](docs/SUPABASE_SETUP.md).

### 3. Create Schema
Run `sql/01_create_schema.sql` in the Supabase SQL Editor.

### 4. Download Data & Run ETL
Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and extract CSVs into `data/` folder.
```bash
python etl/etl_process.py
```

### 5. Run the BI Agent
```bash
python agent/bi_agent.py
```

### 6. Setup Superset
Follow the detailed guide in [docs/SUPERSET_SETUP.md](docs/SUPERSET_SETUP.md).

## Golden Queries (Evaluation Loop)

10 pre-validated SQL queries in `sql/02_golden_queries.sql`:

| # | Query | Purpose |
|---|-------|---------|
| GQ1 | Monthly Revenue | Revenue trends over time |
| GQ2 | Top 10 Categories | Best-selling product categories |
| GQ3 | Customer by State | Geographic distribution |
| GQ4 | Delivery Time by State | Logistics performance |
| GQ5 | Payment Methods | Payment type analysis |
| GQ6 | Top 10 Sellers | Seller performance ranking |
| GQ7 | Revenue Growth Rate | Month-over-month growth |
| GQ8 | Late Delivery Rate | Delivery reliability by category |
| GQ9 | Review Distribution | Customer satisfaction breakdown |
| GQ10 | Weekend vs Weekday | Temporal sales patterns |

## Tech Stack

- **Database**: Supabase (PostgreSQL)
- **ETL**: Python, Pandas, psycopg2
- **AI Agent**: Groq Llama 3.3 70B with function calling
- **MCP Server**: Python MCP SDK (stdio transport)
- **Visualization**: Apache Superset
- **Dataset**: Olist Brazilian E-Commerce (Kaggle)

## Dashboards

1. **Executive Overview** — KPIs, revenue trends, top categories, payment breakdown
2. **Operational Details** — Geographic distribution, delivery performance, seller ranking
3. **Customer Insights** — Review scores, growth rate, weekend vs weekday patterns
