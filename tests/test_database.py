import os
import pytest
from src import database


@pytest.fixture
def db(tmp_path):
    db_path = str(tmp_path / "test.db")
    database.init_db(db_path)
    return db_path


def test_add_and_list_item(db):
    # Seed already has items; add one more
    result = database.add_menu_item(db, "Test Soup", "Soup", 900.0, 15)
    assert isinstance(result, int)
    items = database.get_all_menu_items(db)
    names = [i["name"] for i in items]
    assert "Test Soup" in names


def test_duplicate_name_rejected(db):
    result = database.add_menu_item(db, "Jollof Rice", "Main", 1500.0, 10)
    assert isinstance(result, str)
    assert "Error" in result


def test_get_menu_item(db):
    item = database.get_menu_item(db, 1)
    assert item is not None
    assert item["name"] == "Jollof Rice"


def test_get_missing_item(db):
    item = database.get_menu_item(db, 9999)
    assert item is None


def test_update_item(db):
    ok = database.update_menu_item(db, 1, "Jollof Rice Special", "Main", 1700.0, 45)
    assert ok is True
    item = database.get_menu_item(db, 1)
    assert item["name"] == "Jollof Rice Special"
    assert item["price"] == 1700.0


def test_delete_item(db):
    # Add a fresh item with no sales, then delete it
    new_id = database.add_menu_item(db, "Temp Item", "Temp", 100.0, 5)
    assert isinstance(new_id, int)
    ok = database.delete_menu_item(db, new_id)
    assert ok is True
    assert database.get_menu_item(db, new_id) is None


def test_get_sales_by_date(db):
    sales = database.get_sales_by_date(db, "2024-12-01")
    assert len(sales) >= 1
    assert sales[0]["sale_date"] == "2024-12-01"


def test_get_sales_summary(db):
    summary = database.get_sales_summary(db, "2024-12-01")
    assert summary["revenue"] > 0
    assert summary["quantity_sold"] > 0
    assert summary["best_seller"] is not None


def test_empty_day_summary(db):
    summary = database.get_sales_summary(db, "2099-01-01")
    assert summary["revenue"] == 0
    assert summary["quantity_sold"] == 0
    assert summary["best_seller"] is None


def test_low_stock(db):
    # Seed has various stocks; threshold high enough to catch some
    items = database.get_low_stock(db, 1000)
    assert len(items) > 0
