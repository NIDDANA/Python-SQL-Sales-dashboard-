"""
Python + SQL Sales Dashboard
Connects to SQLite, seeds data, runs SQL queries via Python,
and generates a visual report — combining both skills end-to-end.
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import os

DB_PATH = "sales.db"
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ── Database Setup ────────────────────────────────────────────────────────────

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id   INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    region        TEXT NOT NULL,
    signup_date   TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    unit_price   REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id),
    order_date  TEXT NOT NULL,
    status      TEXT DEFAULT 'completed'
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id    INTEGER PRIMARY KEY,
    order_id   INTEGER REFERENCES orders(order_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity   INTEGER NOT NULL,
    discount   REAL DEFAULT 0.0
);
"""


def seed_data(conn: sqlite3.Connection) -> None:
    """Insert realistic sample data into the database."""
    np.random.seed(42)
    cur = conn.cursor()

    regions = ["North", "South", "East", "West"]
    categories = {
        "Electronics": [("Laptop", 850), ("Phone", 620), ("Tablet", 430), ("Headphones", 120)],
        "Clothing":    [("Jacket", 90), ("Shoes", 75), ("Jeans", 55), ("T-Shirt", 25)],
        "Food":        [("Coffee Beans", 18), ("Protein Bar", 5), ("Green Tea", 12)],
        "Books":       [("Data Science Handbook", 45), ("Python Cookbook", 38), ("SQL Guide", 30)],
        "Sports":      [("Yoga Mat", 35), ("Dumbbells", 60), ("Running Shoes", 95)],
    }

    # Customers
    customers = [(i + 1, f"Customer_{i+1}", regions[i % 4], f"202{i%3+2}-0{(i%9)+1}-01")
                 for i in range(50)]
    cur.executemany("INSERT OR IGNORE INTO customers VALUES (?,?,?,?)", customers)

    # Products
    pid = 1
    products = []
    for cat, items in categories.items():
        for name, price in items:
            products.append((pid, name, cat, price))
            pid += 1
    cur.executemany("INSERT OR IGNORE INTO products VALUES (?,?,?,?)", products)

    # Orders & items
    orders, items = [], []
    oid, iid = 1, 1
    for day in range(365):
        date = pd.Timestamp("2023-01-01") + pd.Timedelta(days=day)
        n_orders = np.random.randint(2, 8)
        for _ in range(n_orders):
            cid = np.random.randint(1, 51)
            status = np.random.choice(["completed", "completed", "completed", "cancelled"])
            orders.append((oid, cid, date.strftime("%Y-%m-%d"), status))
            n_items = np.random.randint(1, 4)
            for _ in range(n_items):
                pid = np.random.randint(1, len(products) + 1)
                qty = np.random.randint(1, 6)
                disc = round(np.random.choice([0, 0, 0, 0.1, 0.15, 0.2]), 2)
                items.append((iid, oid, pid, qty, disc))
                iid += 1
            oid += 1

    cur.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?)", orders)
    cur.executemany("INSERT OR IGNORE INTO order_items VALUES (?,?,?,?,?)", items)
    conn.commit()
    print(f"Seeded {len(customers)} customers, {len(products)} products, {len(orders)} orders.")


# ── SQL Queries via Pandas ────────────────────────────────────────────────────

def query_revenue_by_region(conn):
    sql = """
        SELECT c.region,
               COUNT(DISTINCT o.order_id)                          AS orders,
               ROUND(SUM(oi.quantity * p.unit_price * (1-oi.discount)), 2) AS revenue
        FROM customers c
        JOIN orders o       ON c.customer_id = o.customer_id
        JOIN order_items oi ON o.order_id    = oi.order_id
        JOIN products p     ON oi.product_id = p.product_id
        WHERE o.status = 'completed'
        GROUP BY c.region
        ORDER BY revenue DESC
    """
    return pd.read_sql_query(sql, conn)


def query_monthly_trend(conn):
    sql = """
        SELECT SUBSTR(o.order_date, 1, 7)                              AS month,
               ROUND(SUM(oi.quantity * p.unit_price * (1-oi.discount)), 2) AS revenue
        FROM orders o
        JOIN order_items oi ON o.order_id    = oi.order_id
        JOIN products p     ON oi.product_id = p.product_id
        WHERE o.status = 'completed'
        GROUP BY month
        ORDER BY month
    """
    return pd.read_sql_query(sql, conn)


def query_top_products(conn):
    sql = """
        SELECT p.product_name, p.category,
               SUM(oi.quantity)                                            AS units,
               ROUND(SUM(oi.quantity * p.unit_price * (1-oi.discount)), 2) AS revenue
        FROM products p
        JOIN order_items oi ON p.product_id = oi.product_id
        JOIN orders o       ON oi.order_id  = o.order_id
        WHERE o.status = 'completed'
        GROUP BY p.product_id
        ORDER BY revenue DESC
        LIMIT 8
    """
    return pd.read_sql_query(sql, conn)


def query_category_share(conn):
    sql = """
        SELECT p.category,
               ROUND(SUM(oi.quantity * p.unit_price * (1-oi.discount)), 2) AS revenue
        FROM products p
        JOIN order_items oi ON p.product_id = oi.product_id
        JOIN orders o       ON oi.order_id  = o.order_id
        WHERE o.status = 'completed'
        GROUP BY p.category
        ORDER BY revenue DESC
    """
    return pd.read_sql_query(sql, conn)


# ── Visualization ─────────────────────────────────────────────────────────────

def build_dashboard(region_df, trend_df, products_df, category_df):
    fig = plt.figure(figsize=(16, 10))
    fig.suptitle("Annual Sales Dashboard — Python + SQL", fontsize=18, fontweight="bold", y=0.98)
    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35)

    colors = ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"]

    # 1. Revenue by region (bar)
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.barh(region_df["region"], region_df["revenue"], color=colors[:len(region_df)])
    ax1.set_title("Revenue by Region", fontweight="bold")
    ax1.set_xlabel("Revenue ($)")

    # 2. Monthly trend (line)
    ax2 = fig.add_subplot(gs[0, 1:])
    ax2.plot(trend_df["month"], trend_df["revenue"], color="#3B82F6", linewidth=2, marker="o", markersize=4)
    ax2.fill_between(range(len(trend_df)), trend_df["revenue"], alpha=0.1, color="#3B82F6")
    ax2.set_xticks(range(0, len(trend_df), 2))
    ax2.set_xticklabels(trend_df["month"].iloc[::2], rotation=45, ha="right", fontsize=8)
    ax2.set_title("Monthly Revenue Trend", fontweight="bold")
    ax2.set_ylabel("Revenue ($)")

    # 3. Top products (horizontal bar)
    ax3 = fig.add_subplot(gs[1, :2])
    ax3.barh(products_df["product_name"], products_df["revenue"],
             color="#10B981", edgecolor="white")
    ax3.set_title("Top 8 Products by Revenue", fontweight="bold")
    ax3.set_xlabel("Revenue ($)")
    ax3.invert_yaxis()

    # 4. Category share (pie)
    ax4 = fig.add_subplot(gs[1, 2])
    ax4.pie(category_df["revenue"], labels=category_df["category"],
            autopct="%1.0f%%", colors=colors, startangle=90,
            textprops={"fontsize": 9})
    ax4.set_title("Revenue by Category", fontweight="bold")

    path = os.path.join(OUTPUT_DIR, "sales_dashboard.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    print(f"Dashboard saved to {path}")
    plt.close()


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    print("Setting up database...")
    conn.executescript(SCHEMA_SQL)
    seed_data(conn)

    print("\nRunning SQL queries...")
    region_df   = query_revenue_by_region(conn)
    trend_df    = query_monthly_trend(conn)
    products_df = query_top_products(conn)
    category_df = query_category_share(conn)

    print("\n-- Revenue by Region --")
    print(region_df.to_string(index=False))

    print("\n-- Top Products --")
    print(products_df.to_string(index=False))

    print("\nBuilding dashboard...")
    build_dashboard(region_df, trend_df, products_df, category_df)

    conn.close()
    print("\nDone!")


if __name__ == "__main__":
    main()
