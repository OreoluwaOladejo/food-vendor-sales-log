import os
import csv
import pytest
from src import database
from src import services


@pytest.fixture
def db(tmp_path):
    db_path = str(tmp_path / "test.db")
    database.init_db(db_path)
    return db_path


def test_valid_sale_reduces_stock(db):
    item_before = database.get_menu_item(db, 1)
    stock_before = item_before["stock"]

    result = services.record_sale(db, 1, 2)
    assert isinstance(result, dict)
    assert result["quantity"] == 2
    assert result["total"] == item_before["price"] * 2

    item_after = database.get_menu_item(db, 1)
    assert item_after["stock"] == stock_before - 2


def test_sale_too_much_quantity_rejected(db):
    item_before = database.get_menu_item(db, 1)
    stock_before = item_before["stock"]

    result = services.record_sale(db, 1, stock_before + 10)
    assert isinstance(result, str)
    assert "Not enough stock" in result

    item_after = database.get_menu_item(db, 1)
    assert item_after["stock"] == stock_before


def test_sale_missing_item(db):
    result = services.record_sale(db, 9999, 1)
    assert isinstance(result, str)
    assert "does not exist" in result


def test_daily_summary_known_data(db):
    summary = services.daily_summary(db, "2024-12-01")
    assert summary["revenue"] > 0
    assert summary["quantity_sold"] > 0
    assert summary["best_seller"] is not None


def test_low_stock_alert(db):
    items = services.low_stock_alert(db, 35)
    # Meat Pie has 35, Chicken 30, etc.
    assert isinstance(items, list)
    for item in items:
        assert item["stock"] <= 35


def test_export_daily_report(db, tmp_path):
    path = str(tmp_path / "report.csv")
    result = services.export_daily_report(db, "2024-12-01", path)
    assert result is True
    assert os.path.exists(path)

    with open(path, "r") as f:
        reader = csv.reader(f)
        rows = list(reader)
    assert len(rows) >= 2  # header + at least one sale
    assert rows[0][0] == "id"
