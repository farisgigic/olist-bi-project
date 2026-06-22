# Final Presentation Outline
## Olist E-Commerce BI Agent — IT 501 Final Exam

---

## Slide 1: Title
- **Project Title**: Olist E-Commerce Business Intelligence Agent
- Student Name, Date
- IT 501 — Business Intelligence

---

## Slide 2: Business Value Insights (The "Why")
- **Problem**: Business analysts need quick access to e-commerce insights without writing SQL
- **Solution**: AI-powered BI Agent that translates natural language to SQL queries
- **Value**: Reduces time-to-insight from hours to seconds
- **Use Case**: Olist marketplace — 100K+ orders, 32K+ products, 3K+ sellers across Brazil (2016-2018)

---

## Slide 3: Architectural Insights (The "How")
- **Architecture Diagram** showing:
  - Kaggle CSV Data → ETL (Python/Pandas) → Supabase PostgreSQL (Star Schema)
  - MCP Server → BI Agent (OpenAI GPT-4o) → Natural Language Interface
  - Supabase → Apache Superset → Dashboards
- **Key Design Decisions**:
  - Star schema for optimized analytical queries
  - MCP protocol for standardized AI-database communication
  - Surrogate keys for dimension tables

---

## Slide 4: Data Architecture
- **Star Schema Design**: Show the schema diagram
  - 1 Fact Table: `fact_order_items` (112K+ rows)
  - 6 Dimension Tables: customer, product, seller, date, order, payment_type
- **Normalization**: How raw CSVs were transformed into dimensional model
- **Foreign Key Relationships**: Visual diagram

---

## Slide 5: Efficiency Gains
- **Before**: Analyst writes SQL manually (10-30 min per query)
- **After**: Ask a question in English, get results in seconds
- **ETL Pipeline**: Automated, idempotent, batch-processed
- **Golden Queries**: 10 pre-validated queries ensure accuracy

---

## Slide 6: Data Flow
- **Flow Diagram**:
  1. Raw CSVs (8 files from Kaggle)
  2. ETL Process (Python + Pandas + psycopg2)
  3. Supabase PostgreSQL (Star Schema)
  4. MCP Server (exposes schema + query execution)
  5. BI Agent (OpenAI function calling)
  6. Apache Superset (Dashboards)

---

## Slide 7: Error Handling
- **ETL**: ON CONFLICT for idempotent loads, batch processing, rollback on failure
- **MCP Server**: Read-only queries only (SELECT/WITH), row limit (500), error JSON responses
- **Agent**: Tool calling with validation, conversation history for context
- **Data Quality**: NULL handling, deduplication, type coercion

---

## Slide 8: Three Hidden Insights
1. **Weekend Revenue Drop**: Weekend orders generate ~30% less revenue than weekdays, suggesting marketing opportunity for weekend promotions
2. **Late Delivery Correlation**: Product categories with heavier items (furniture, appliances) have significantly higher late delivery rates — supply chain optimization needed
3. **Payment Installments Pattern**: Higher-value orders use more installments (avg 3-4), and credit card dominates at ~74% of payments — partnership opportunity with financial institutions

---

## Slide 9: Superset Dashboards (Screenshots)
- Dashboard 1: Executive Overview
- Dashboard 2: Operational Details
- Dashboard 3: Customer Insights

---

## Slide 10: Self-Reflection — Trade-offs
- **Why an Agent vs. Manual SQL?**
  - Pros: Accessibility for non-technical users, faster iteration, natural language UX
  - Cons: Token cost, potential hallucination, slower than direct SQL for experts
  - Trade-off: Flexibility vs. precision — agent is best for exploration, manual SQL for production reports
- **Star vs. Snowflake Schema?**
  - Chose star for simplicity and query performance
  - Snowflake would reduce redundancy but adds JOIN complexity

---

## Slide 11: Demo (Video)
- Show: User asks "What are the top 5 product categories by revenue?"
- Show: Agent generates SQL, executes via MCP, returns formatted results
- Show: Superset dashboard updating with corresponding visualization

---

## Slide 12: GitHub Repository & Links
- GitHub repo link
- Supabase project info
- Tech stack summary
