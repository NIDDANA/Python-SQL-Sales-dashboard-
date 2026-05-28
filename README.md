# 📈 Python + SQL Sales Dashboard

An end-to-end project combining **Python** and **SQL** (SQLite) to build a complete sales analytics pipeline — from database setup and data seeding, to SQL querying via Pandas, to a multi-panel matplotlib dashboard.

## What It Does
1. Creates a normalized SQLite database (customers, products, orders, order_items)
2. Seeds 365 days of realistic sales data programmatically
3. Runs 4 business SQL queries via `pd.read_sql_query()`
4. Renders a 4-panel dashboard image

## Dashboard Panels
- Revenue by region (bar chart)
- Monthly revenue trend with fill (line chart)
- Top 8 products by revenue (horizontal bar)
- Category revenue share (pie chart)

## Tech Stack
`Python` `SQLite3` `Pandas` `Matplotlib` `SQL`

## Setup

```bash
git clone https://github.com/NIDDANA/python-sql-sales-dashboard.git
cd python-sql-sales-dashboard
pip install -r requirements.txt
python dashboard.py
```

## Output
- `sales.db` — SQLite database
- `output/sales_dashboard.png` — 4-panel dashboard

## Key Concepts
- Relational schema design with foreign keys
- Multi-table JOINs inside Python via `pd.read_sql_query()`
- Aggregations: SUM, COUNT, GROUP BY, ORDER BY
- Data seeding with NumPy random generation
- Matplotlib GridSpec layout

## Project Structure
```
python-sql-sales-dashboard/
├── dashboard.py      # Main script (DB + queries + charts)
├── requirements.txt
├── output/           # Generated dashboard image
└── README.md
```
