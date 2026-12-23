import os
import sys
import logging
from datetime import datetime

# Make sure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.logger_config import setup_logging
from src import database
from src import services
from src.models import MenuItem

DB_PATH = "food_vendor.db"


def is_valid_date(text):
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def get_input(prompt):
    value = input(prompt).strip()
    return value


def view_menu():
    items = database.get_all_menu_items(DB_PATH)
    if not items:
        print("Menu is empty.")
        return
    print("\n--- Menu ---")
    print("{:<5} {:<20} {:<12} {:<10} {:<8}".format("ID", "Name", "Category", "Price", "Stock"))
    print("-" * 55)
    for item in items:
        print("{:<5} {:<20} {:<12} {:<10.2f} {:<8}".format(
            item["id"], item["name"], item["category"] or "", item["price"], item["stock"]
        ))
    print()


def add_menu_item():
    name = get_input("Name: ")
    category = get_input("Category: ")
    price_str = get_input("Price: ")
    stock_str = get_input("Stock: ")

    try:
        item = MenuItem(name, category, price_str, stock_str)
    except ValueError as e:
        print("Invalid input: " + str(e))
        logging.warning("Invalid menu item input: " + str(e))
        return

    result = database.add_menu_item(DB_PATH, item.name, item.category, item.price, item.stock)
    if isinstance(result, str):
        print(result)
        logging.warning(result)
    else:
        print("Added menu item with id " + str(result))


def update_menu_item():
    id_str = get_input("Item ID to update: ")
    try:
        item_id = int(id_str)
    except ValueError:
        print("ID must be a number.")
        return

    existing = database.get_menu_item(DB_PATH, item_id)
    if existing is None:
        print("Item not found.")
        return

    print("Current: {} | {} | {} | stock {}".format(
        existing["name"], existing["category"], existing["price"], existing["stock"]
    ))
    name = get_input("New name (or Enter to keep): ")
    category = get_input("New category (or Enter to keep): ")
    price_str = get_input("New price (or Enter to keep): ")
    stock_str = get_input("New stock (or Enter to keep): ")

    if name == "":
        name = existing["name"]
    if category == "":
        category = existing["category"]
    if price_str == "":
        price = existing["price"]
    else:
        price = price_str
    if stock_str == "":
        stock = existing["stock"]
    else:
        stock = stock_str

    try:
        item = MenuItem(name, category, price, stock, item_id=item_id)
    except ValueError as e:
        print("Invalid input: " + str(e))
        logging.warning("Invalid update input: " + str(e))
        return

    result = database.update_menu_item(DB_PATH, item_id, item.name, item.category, item.price, item.stock)
    if result is True:
        print("Item updated.")
    elif result is False:
        print("Item not found.")
    else:
        print(result)
        logging.warning(str(result))


def remove_menu_item():
    id_str = get_input("Item ID to remove: ")
    try:
        item_id = int(id_str)
    except ValueError:
        print("ID must be a number.")
        return

    result = database.delete_menu_item(DB_PATH, item_id)
    if result is True:
        print("Item deleted.")
    elif result is False:
        print("Item not found.")
    else:
        print(result)
        logging.warning(str(result))


def record_sale():
    id_str = get_input("Menu item ID: ")
    qty_str = get_input("Quantity: ")
    try:
        item_id = int(id_str)
    except ValueError:
        print("ID must be a number.")
        return

    result = services.record_sale(DB_PATH, item_id, qty_str)
    if isinstance(result, dict):
        print("\n--- Receipt ---")
        print("Sale ID: {}".format(result["sale_id"]))
        print("Item: {}".format(result["item_name"]))
        print("Quantity: {}".format(result["quantity"]))
        print("Unit price: {:.2f}".format(result["unit_price"]))
        print("Total: {:.2f}".format(result["total"]))
        print("Date: {}".format(result["sale_date"]))
        print()
    else:
        print(result)


def view_sales_by_date():
    sale_date = get_input("Date (YYYY-MM-DD): ")
    if not is_valid_date(sale_date):
        print("Invalid date format. Use YYYY-MM-DD.")
        return

    sales = database.get_sales_by_date(DB_PATH, sale_date)
    if not sales:
        print("No sales for that date.")
        return

    print("\n--- Sales on {} ---".format(sale_date))
    print("{:<5} {:<20} {:<8} {:<10} {:<10}".format("ID", "Item", "Qty", "Unit", "Total"))
    print("-" * 55)
    for s in sales:
        print("{:<5} {:<20} {:<8} {:<10.2f} {:<10.2f}".format(
            s["id"], s["name"], s["quantity"], s["unit_price"], s["total"]
        ))
    print()


def show_daily_summary():
    sale_date = get_input("Date (YYYY-MM-DD): ")
    if not is_valid_date(sale_date):
        print("Invalid date format. Use YYYY-MM-DD.")
        return

    summary = services.daily_summary(DB_PATH, sale_date)
    print("\n--- Daily Summary for {} ---".format(sale_date))
    print("Revenue: {:.2f}".format(summary["revenue"]))
    print("Items sold: {}".format(summary["quantity_sold"]))
    if summary["best_seller"]:
        print("Best seller: {} ({} sold)".format(
            summary["best_seller"]["name"], summary["best_seller"]["sold"]
        ))
    else:
        print("Best seller: (none)")
    print()


def show_low_stock():
    thresh_str = get_input("Threshold (default 10): ")
    if thresh_str == "":
        threshold = 10
    else:
        try:
            threshold = int(thresh_str)
        except ValueError:
            print("Threshold must be a whole number.")
            return

    items = services.low_stock_alert(DB_PATH, threshold)
    if not items:
        print("No items at or below threshold {}.".format(threshold))
        return

    print("\n--- Low Stock (threshold {}) ---".format(threshold))
    print("{:<5} {:<20} {:<12} {:<8}".format("ID", "Name", "Category", "Stock"))
    print("-" * 45)
    for item in items:
        print("{:<5} {:<20} {:<12} {:<8}".format(
            item["id"], item["name"], item["category"] or "", item["stock"]
        ))
    print()


def export_report():
    sale_date = get_input("Date (YYYY-MM-DD): ")
    if not is_valid_date(sale_date):
        print("Invalid date format. Use YYYY-MM-DD.")
        return

    os.makedirs("reports", exist_ok=True)
    path = os.path.join("reports", "sales_{}.csv".format(sale_date))
    result = services.export_daily_report(DB_PATH, sale_date, path)
    if result is True:
        print("Report saved to " + path)
    else:
        print(result)


def print_menu():
    print("\n===== Food Vendor Sales Log =====")
    print("1. View menu")
    print("2. Add menu item")
    print("3. Update menu item")
    print("4. Remove menu item")
    print("5. Record a sale")
    print("6. View sales by date")
    print("7. Daily summary")
    print("8. Low-stock alert")
    print("9. Export daily report")
    print("0. Exit")
    print("=================================")


def main():
    setup_logging()
    logging.info("App started")

    try:
        database.init_db(DB_PATH)
    except Exception as e:
        print("Failed to init database: " + str(e))
        logging.error("DB init failed: " + str(e))
        return

    while True:
        try:
            print_menu()
            choice = get_input("Choice: ")

            if choice == "1":
                view_menu()
            elif choice == "2":
                add_menu_item()
            elif choice == "3":
                update_menu_item()
            elif choice == "4":
                remove_menu_item()
            elif choice == "5":
                record_sale()
            elif choice == "6":
                view_sales_by_date()
            elif choice == "7":
                show_daily_summary()
            elif choice == "8":
                show_low_stock()
            elif choice == "9":
                export_report()
            elif choice == "0":
                print("Goodbye.")
                logging.info("App exited")
                break
            else:
                print("Invalid choice. Enter 0-9.")
        except KeyboardInterrupt:
            print("\nInterrupted. Exiting.")
            logging.info("App interrupted by user")
            break
        except Exception as e:
            print("Unexpected error: " + str(e))
            logging.error("Unexpected error: " + str(e))


if __name__ == "__main__":
    main()
