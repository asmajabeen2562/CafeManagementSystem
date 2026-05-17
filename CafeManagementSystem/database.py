import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cafe.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_number TEXT DEFAULT 'Counter',
            total REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_name TEXT,
            qty INTEGER,
            price REAL,
            FOREIGN KEY(order_id) REFERENCES orders(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            rating INTEGER,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("SELECT COUNT(*) FROM menu_items")
    if c.fetchone()[0] == 0:
        items = [
            ("Espresso", "Coffee", 250),
            ("Cappuccino", "Coffee", 350),
            ("Latte", "Coffee", 380),
            ("Americano", "Coffee", 300),
            ("Cold Brew", "Coffee", 420),
            ("Chocolate Muffin", "Bakery", 180),
            ("Croissant", "Bakery", 220),
            ("Chocolate Donut", "Bakery", 150),
            ("Club Sandwich", "Food", 550),
            ("Caesar Salad", "Food", 480),
            ("Chicken Wrap", "Food", 520),
            ("Green Tea", "Beverages", 200),
            ("Mango Smoothie", "Beverages", 350),
            ("Fresh Orange Juice", "Beverages", 280),
            ("Blueberry Cheesecake", "Dessert", 450),
        ]
        c.executemany("INSERT INTO menu_items (name,category,price) VALUES (?,?,?)", items)

    conn.commit()
    conn.close()

def get_menu_items(category=None):
    conn = get_connection()
    c = conn.cursor()
    if category and category != "All":
        c.execute("SELECT * FROM menu_items WHERE category=? ORDER BY name", (category,))
    else:
        c.execute("SELECT * FROM menu_items ORDER BY category, name")
    rows = c.fetchall()
    conn.close()
    return rows

def add_menu_item(name, category, price):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO menu_items (name,category,price) VALUES (?,?,?)", (name, category, price))
    conn.commit()
    conn.close()

def delete_menu_item(item_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM menu_items WHERE id=?", (item_id,))
    conn.commit()
    conn.close()

def update_menu_item(item_id, name, category, price):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE menu_items SET name=?,category=?,price=? WHERE id=?",
              (name, category, price, item_id))
    conn.commit()
    conn.close()

def save_order(items, total, table_number="Counter"):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO orders (total,table_number,status) VALUES (?,?,?)",
              (total, table_number, "Pending"))
    order_id = c.lastrowid
    for item in items:
        c.execute("INSERT INTO order_items (order_id,item_name,qty,price) VALUES (?,?,?,?)",
                  (order_id, item["name"], item["qty"], item["price"]))
    conn.commit()
    conn.close()
    return order_id

def get_order_status(order_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT status FROM orders WHERE id=?", (order_id,))
    row = c.fetchone()
    conn.close()
    return row["status"] if row else "Unknown"

def update_order_status(order_id, status):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()

def get_all_orders():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM orders ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_order_items(order_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_recent_orders(limit=10):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_stats():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM orders")
    total_orders = c.fetchone()[0]
    c.execute("SELECT COALESCE(SUM(total),0) FROM orders")
    total_revenue = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM menu_items")
    total_items = c.fetchone()[0]
    c.execute("""
        SELECT date(created_at) as day, COUNT(*) as cnt, COALESCE(SUM(total),0) as rev
        FROM orders WHERE created_at >= date('now','-6 days')
        GROUP BY day ORDER BY day
    """)
    daily = c.fetchall()
    conn.close()
    return {"total_orders": total_orders, "total_revenue": total_revenue,
            "total_items": total_items, "daily": daily}

def save_feedback(order_id, rating, comment):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO feedback (order_id,rating,comment) VALUES (?,?,?)",
              (order_id, rating, comment))
    conn.commit()
    conn.close()

def get_all_feedback():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM feedback ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_avg_rating():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COALESCE(AVG(rating),0) FROM feedback")
    avg = c.fetchone()[0]
    conn.close()
    return round(avg, 1)

initialize_db()