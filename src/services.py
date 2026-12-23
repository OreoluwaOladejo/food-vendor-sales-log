import csv
import logging
from datetime import date

from src import database
from src.models import MenuItem, Sale

logger = logging.getLogger()


def record_sale(db_path, item_id, quantity):
    """
    Look up item, check stock, then insert sale and reduce stock in one transaction.
    Returns receipt dict on success, or error string on failure.
    """
    item = database.get_menu_item(db_path, item_id)
    if item is None:
        msg = "Item with id {} does not exist".format(item_id)
        logger.warning(msg)
        return msg

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        msg = "Quantity must be a whole number"
        logger.warning(msg)
        return msg

    if quantity <= 0:
        msg = "Quantity must be greater than 0"
        logger.warning(msg)
        return msg

    if quantity > item["stock"]:
        msg = "Not enough stock. Available: {}, requested: {}".format(item["stock"], quantity)
        logger.warning(msg)
        return msg

    unit_price = item["price"]
    total = quantity * unit_price
    today = date.today().isoformat()

    # One transaction: insert sale AND reduce stock
    conn = None
    try:
        conn = database.get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO sales (menu_item_id, quantity, unit_price, total, sale_date) VALUES (?, ?, ?, ?, ?)",
            (item_id, quantity, unit_price, total, today)
        )
        sale_id = cursor.lastrowid

        cursor.execute(
            "UPDATE menu_items SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (quantity, item_id, quantity)
        )
        if cursor.rowcount == 0:
            conn.rollback()
            msg = "Stock update failed"
            logger.error(msg)
            return msg

        conn.commit()

        receipt = {
            "sale_id": sale_id,
            "item_name": item["name"],
            "quantity": quantity,
            "unit_price": unit_price,
            "total": total,
            "sale_date": today
        }
        logger.info("Sale recorded: {} x {} = {}".format(quantity, item["name"], total))
        return receipt
    except Exception as e:
        if conn:
            conn.rollback()
        msg = "Database error while recording sale: " + str(e)
        logger.error(msg)
        return msg
    finally:
        if conn:
            conn.close()


def daily_summary(db_path, sale_date):
    summary = database.get_sales_summary(db_path, sale_date)
    return summary


def low_stock_alert(db_path, threshold):
    items = database.get_low_stock(db_path, threshold)
    return items


def export_daily_report(db_path, sale_date, path):
    sales = database.get_sales_by_date(db_path, sale_date)
    try:
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "menu_item_id", "name", "quantity", "unit_price", "total", "sale_date"])
            for s in sales:
                writer.writerow([
                    s["id"],
                    s["menu_item_id"],
                    s["name"],
                    s["quantity"],
                    s["unit_price"],
                    s["total"],
                    s["sale_date"]
                ])
        return True
    except (IOError, OSError) as e:
        logger.error("Failed to write report: " + str(e))
        return "Error writing file: " + str(e)
