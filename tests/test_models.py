import pytest
from src.models import MenuItem, Sale


def test_menu_item_valid():
    item = MenuItem("Jollof Rice", "Main", 1500, 20)
    assert item.name == "Jollof Rice"
    assert item.price == 1500.0
    assert item.stock == 20


def test_menu_item_empty_name():
    with pytest.raises(ValueError):
        MenuItem("", "Main", 100, 5)


def test_menu_item_negative_price():
    with pytest.raises(ValueError):
        MenuItem("Rice", "Main", -10, 5)


def test_menu_item_zero_price():
    with pytest.raises(ValueError):
        MenuItem("Rice", "Main", 0, 5)


def test_menu_item_text_price():
    with pytest.raises(ValueError):
        MenuItem("Rice", "Main", "abc", 5)


def test_menu_item_negative_stock():
    with pytest.raises(ValueError):
        MenuItem("Rice", "Main", 100, -1)


def test_sale_valid():
    sale = Sale(1, 2, 1500.0, "2024-12-01")
    assert sale.quantity == 2
    assert sale.total == 3000.0
    assert sale.sale_date == "2024-12-01"


def test_sale_zero_quantity():
    with pytest.raises(ValueError):
        Sale(1, 0, 100, "2024-12-01")


def test_sale_bad_date():
    with pytest.raises(ValueError):
        Sale(1, 1, 100, "01-12-2024")
