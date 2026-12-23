from datetime import datetime


class MenuItem:
    def __init__(self, name, category, price, stock, item_id=None):
        if name is None or str(name).strip() == "":
            raise ValueError("Name cannot be empty")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError("Price must be a number")
        if price <= 0:
            raise ValueError("Price must be greater than 0")
        try:
            stock = int(stock)
        except (TypeError, ValueError):
            raise ValueError("Stock must be a whole number")
        if stock < 0:
            raise ValueError("Stock cannot be negative")

        self.id = item_id
        self.name = str(name).strip()
        self.category = category
        self.price = price
        self.stock = stock

    def __repr__(self):
        return "MenuItem(id={}, name={}, category={}, price={}, stock={})".format(
            self.id, self.name, self.category, self.price, self.stock
        )


class Sale:
    def __init__(self, menu_item_id, quantity, unit_price, sale_date, sale_id=None):
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            raise ValueError("Quantity must be a whole number")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        try:
            unit_price = float(unit_price)
        except (TypeError, ValueError):
            raise ValueError("Unit price must be a number")
        if unit_price <= 0:
            raise ValueError("Unit price must be greater than 0")

        # Validate date format YYYY-MM-DD
        try:
            datetime.strptime(str(sale_date), "%Y-%m-%d")
        except (TypeError, ValueError):
            raise ValueError("Date must be in YYYY-MM-DD format")

        self.id = sale_id
        self.menu_item_id = menu_item_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.total = quantity * unit_price
        self.sale_date = str(sale_date)

    def __repr__(self):
        return "Sale(id={}, menu_item_id={}, quantity={}, unit_price={}, total={}, sale_date={})".format(
            self.id, self.menu_item_id, self.quantity, self.unit_price, self.total, self.sale_date
        )
