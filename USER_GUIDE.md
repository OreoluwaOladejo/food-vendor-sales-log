# User Guide — Food Vendor Sales Log

This guide is written for the food vendor who will use the app day to day.

## Starting the App
1. Open a terminal in the project folder.
2. Activate the virtual environment if you use one.
3. Run: `python -m src.main`
4. You will see a numbered menu. Type the number and press Enter.

## Menu Options

### 1. View menu
Shows every item with ID, name, category, price, and current stock.
Use the ID numbers when recording sales or updating items.

### 2. Add menu item
You will be asked for:
- Name (required, must be unique)
- Category (e.g. Main, Drink, Snack)
- Price (must be a positive number)
- Stock (must be a whole number, zero or more)

If the name already exists or the numbers are invalid, you will see an error message.

### 3. Update menu item
Enter the item ID. The current values are shown.
Press Enter on any field you want to leave unchanged.
Invalid numbers will be rejected with a clear message.

### 4. Remove menu item
Enter the item ID.
If the item has been used in past sales, deletion is blocked so history stays intact.
If the item is not found, you will be told.

### 5. Record a sale
Enter the menu item ID and the quantity sold.
- If the item does not exist, the sale is rejected.
- If quantity is more than current stock, the sale is rejected and stock is left unchanged.
- On success you get a short receipt (sale ID, item name, quantity, unit price, total, date).
The price used is the current menu price at the time of the sale (a snapshot).

### 6. View sales by date
Enter a date in the form YYYY-MM-DD (example: 2024-12-01).
All sales for that day are listed with item name, quantity, unit price, and total.

### 7. Daily summary
Enter a date (YYYY-MM-DD).
You see:
- Total revenue for the day
- Total quantity of items sold
- Best seller (item with the highest quantity sold that day)

Empty days show zero revenue and no best seller — not an error.

### 8. Low-stock alert
Enter a threshold number (or press Enter for the default of 10).
All items whose stock is at or below that number are listed, lowest stock first.

### 9. Export daily report
Enter a date (YYYY-MM-DD).
A CSV file is written to the `reports/` folder, named `sales_YYYY-MM-DD.csv`.
Open it in any spreadsheet program.

### 0. Exit
Closes the app cleanly.

## Common Mistakes and Error Messages

| What you might see | What it means | What to do |
|--------------------|---------------|------------|
| Name cannot be empty | You left the name blank | Type a name |
| Price must be greater than 0 | Price was zero, negative, or not a number | Enter a positive number |
| Stock cannot be negative | Stock was negative or not a whole number | Enter 0 or a positive whole number |
| Error: duplicate name... | That name is already on the menu | Choose a different name |
| Item with id X does not exist | Wrong ID when recording a sale | Use option 1 to check IDs |
| Not enough stock. Available: N, requested: M | You tried to sell more than you have | Sell a smaller quantity or restock first |
| Invalid date format. Use YYYY-MM-DD | Date was typed wrong | Example: 2024-12-23 |
| cannot delete, item is referenced by sales | Item has past sales | Leave it on the menu or archive it outside the app |

## Tips
- Always check the menu (option 1) before recording a sale so you use the correct ID.
- Restock by using option 3 (Update) and raising the stock number.
- Export the daily report at the end of each day for your records.
- The file `app.log` records sales, warnings, and errors if you need to look back.
