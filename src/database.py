import sqlite3
import os


def get_connection(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        # Run schema
        schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema.sql")
        with open(schema_path, "r") as f:
            schema_sql = f.read()
        cursor.executescript(schema_sql)

        # Load seed only if menu is empty
        cursor.execute("SELECT COUNT(*) FROM menu_items")
        count = cursor.fetchone()[0]
        if count == 0:
            seed_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "seed.sql")
            with open(seed_path, "r") as f:
                seed_sql = f.read()
            cursor.executescript(seed_sql)

        conn.commit()
        return True
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        raise Exception("Database init failed: " + str(e))
    finally:
        if conn:
            conn.close()


def add_menu_item(db_path, name, category, price, stock):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO menu_items (name, category, price, stock) VALUES (?, ?, ?, ?)",
            (name, category, price, stock)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        return "Error: duplicate name or invalid data - " + str(e)
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return "Error: " + str(e)
    finally:
        if conn:
            conn.close()


def get_all_menu_items(db_path):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, category, price, stock FROM menu_items ORDER BY id")
        rows = cursor.fetchall()
        items = []
        for row in rows:
            items.append({
                "id": row["id"],
                "name": row["name"],
                "category": row["category"],
                "price": row["price"],
                "stock": row["stock"]
            })
        return items
    except sqlite3.Error as e:
        return []
    finally:
        if conn:
            conn.close()


def get_menu_item(db_path, item_id):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, category, price, stock FROM menu_items WHERE id = ?",
            (item_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "name": row["name"],
            "category": row["category"],
            "price": row["price"],
            "stock": row["stock"]
        }
    except sqlite3.Error as e:
        return None
    finally:
        if conn:
            conn.close()


def update_menu_item(db_path, item_id, name, category, price, stock):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE menu_items SET name = ?, category = ?, price = ?, stock = ? WHERE id = ?",
            (name, category, price, stock, item_id)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return False
        return True
    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        return "Error: duplicate name or invalid data - " + str(e)
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return "Error: " + str(e)
    finally:
        if conn:
            conn.close()


def delete_menu_item(db_path, item_id):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM menu_items WHERE id = ?", (item_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False
        return True
    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        return "Error: cannot delete, item is referenced by sales - " + str(e)
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return "Error: " + str(e)
    finally:
        if conn:
            conn.close()


def insert_sale(db_path, menu_item_id, quantity, unit_price, total, sale_date):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO sales (menu_item_id, quantity, unit_price, total, sale_date) VALUES (?, ?, ?, ?, ?)",
            (menu_item_id, quantity, unit_price, total, sale_date)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        return "Error: bad foreign key or invalid data - " + str(e)
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return "Error: " + str(e)
    finally:
        if conn:
            conn.close()


def get_sales_by_date(db_path, sale_date):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT s.id, s.menu_item_id, m.name, s.quantity, s.unit_price, s.total, s.sale_date
            FROM sales s
            JOIN menu_items m ON s.menu_item_id = m.id
            WHERE s.sale_date = ?
            ORDER BY s.id
            """,
            (sale_date,)
        )
        rows = cursor.fetchall()
        sales = []
        for row in rows:
            sales.append({
                "id": row["id"],
                "menu_item_id": row["menu_item_id"],
                "name": row["name"],
                "quantity": row["quantity"],
                "unit_price": row["unit_price"],
                "total": row["total"],
                "sale_date": row["sale_date"]
            })
        return sales
    except sqlite3.Error as e:
        return []
    finally:
        if conn:
            conn.close()


def get_sales_summary(db_path, sale_date):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        # Total revenue and quantity
        cursor.execute(
            "SELECT COALESCE(SUM(total), 0) as revenue, COALESCE(SUM(quantity), 0) as qty FROM sales WHERE sale_date = ?",
            (sale_date,)
        )
        row = cursor.fetchone()
        revenue = row["revenue"]
        qty = row["qty"]

        # Best seller (item with highest quantity sold that day)
        cursor.execute(
            """
            SELECT m.name, SUM(s.quantity) as sold
            FROM sales s
            JOIN menu_items m ON s.menu_item_id = m.id
            WHERE s.sale_date = ?
            GROUP BY s.menu_item_id
            ORDER BY sold DESC
            LIMIT 1
            """,
            (sale_date,)
        )
        best = cursor.fetchone()
        best_seller = None
        if best is not None:
            best_seller = {"name": best["name"], "sold": best["sold"]}

        return {
            "revenue": revenue,
            "quantity_sold": qty,
            "best_seller": best_seller
        }
    except sqlite3.Error as e:
        return {"revenue": 0, "quantity_sold": 0, "best_seller": None}
    finally:
        if conn:
            conn.close()


def get_low_stock(db_path, threshold):
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, category, price, stock FROM menu_items WHERE stock <= ? ORDER BY stock ASC",
            (threshold,)
        )
        rows = cursor.fetchall()
        items = []
        for row in rows:
            items.append({
                "id": row["id"],
                "name": row["name"],
                "category": row["category"],
                "price": row["price"],
                "stock": row["stock"]
            })
        return items
    except sqlite3.Error as e:
        return []
    finally:
        if conn:
            conn.close()


def reduce_stock(db_path, item_id, quantity):
    """Helper used inside a transaction by services. Returns True/False or error string."""
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE menu_items SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (quantity, item_id, quantity)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return False
        return True
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return "Error: " + str(e)
    finally:
        if conn:
            conn.close()
