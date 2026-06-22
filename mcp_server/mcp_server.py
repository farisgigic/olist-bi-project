"""
MCP (Model Context Protocol) Server for Olist BI Agent.
Exposes the Supabase PostgreSQL schema and query execution to the AI agent.
"""

import json
import os
import logging
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

mcp = FastMCP("olist-bi-mcp", instructions="Olist E-Commerce BI data warehouse MCP server")


def _get_connection():
    return psycopg2.connect(
        host=os.getenv("SUPABASE_HOST"),
        port=os.getenv("SUPABASE_PORT", "5432"),
        database=os.getenv("SUPABASE_DATABASE", "postgres"),
        user=os.getenv("SUPABASE_USER", "postgres"),
        password=os.getenv("SUPABASE_PASSWORD"),
    )


@mcp.tool()
def get_schema() -> str:
    """Returns the full data warehouse schema (tables, columns, types, and foreign keys)."""
    conn = _get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT table_name, column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name IN (
                  'fact_order_items', 'dim_customer', 'dim_product',
                  'dim_seller', 'dim_date', 'dim_order', 'dim_payment_type'
              )
            ORDER BY table_name, ordinal_position
        """)
        rows = cur.fetchall()

        schema = {}
        for table, col, dtype, nullable in rows:
            if table not in schema:
                schema[table] = []
            schema[table].append({
                "column": col,
                "type": dtype,
                "nullable": nullable
            })

        return json.dumps(schema, indent=2)
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def execute_query(sql: str) -> str:
    """
    Executes a read-only SQL query against the Olist data warehouse and returns results as JSON.
    Only SELECT statements are allowed.
    """
    sql_stripped = sql.strip().upper()
    if not sql_stripped.startswith("SELECT") and not sql_stripped.startswith("WITH"):
        return json.dumps({"error": "Only SELECT queries are allowed."})

    conn = _get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql)
        columns = [desc[0] for desc in cur.description]
        rows = cur.fetchall()

        # Limit output size
        max_rows = 500
        if len(rows) > max_rows:
            rows = rows[:max_rows]
            truncated = True
        else:
            truncated = False

        results = [dict(zip(columns, row)) for row in rows]
        response = {
            "columns": columns,
            "row_count": len(results),
            "truncated": truncated,
            "data": results,
        }
        return json.dumps(response, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def get_table_stats() -> str:
    """Returns row counts for all tables in the data warehouse."""
    tables = [
        "fact_order_items", "dim_customer", "dim_product",
        "dim_seller", "dim_date", "dim_order", "dim_payment_type",
    ]
    conn = _get_connection()
    cur = conn.cursor()
    try:
        stats = {}
        for table in tables:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            stats[table] = cur.fetchone()[0]
        return json.dumps(stats, indent=2)
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def get_sample_data(table_name: str, limit: int = 5) -> str:
    """Returns sample rows from a specified table. Only warehouse tables are accessible."""
    allowed = {
        "fact_order_items", "dim_customer", "dim_product",
        "dim_seller", "dim_date", "dim_order", "dim_payment_type",
    }
    if table_name not in allowed:
        return json.dumps({"error": f"Table '{table_name}' not accessible. Allowed: {sorted(allowed)}"})

    conn = _get_connection()
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT * FROM {table_name} LIMIT %s", (limit,))
        columns = [desc[0] for desc in cur.description]
        rows = cur.fetchall()
        results = [dict(zip(columns, row)) for row in rows]
        return json.dumps(results, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": str(e)})
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")
