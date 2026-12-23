# Food Vendor Sales Log
## Full commit history: https://github.com/OreoluwaOladejo/food-vendor-sales-log
## Problem and Solution
Small food vendors often track sales on paper or in spreadsheets. This project provides a simple command-line tool to manage a menu, record sales against stock, view daily summaries, and export reports — all backed by SQLite.

## Features
- View, add, update, and remove menu items
- Record a sale (checks stock, stores price snapshot, updates stock in one transaction)
- View sales by date
- Daily summary (revenue, items sold, best seller)
- Low-stock alert
- Export daily sales to CSV
- Logging of important events to `app.log`

## Architecture and File Structure
```
food-vendor-sales-log/
├── README.md
├── USER_GUIDE.md
├── PROJECT_BRIEF.md
├── requirements.txt
├── .gitignore
├── schema.sql
├── seed.sql
├── src/
│   ├── database.py      # All SQL lives here
│   ├── models.py        # MenuItem and Sale classes with validation
│   ├── services.py      # Business rules (record sale, summaries, export)
│   ├── logger_config.py
│   └── main.py          # Menu and input only, no SQL
├── tests/
│   ├── test_models.py
│   ├── test_database.py
│   └── test_services.py
├── screenshots/
└── reports/
```

## Table Schema
**menu_items**
| Column   | Type    | Notes                          |
|----------|---------|--------------------------------|
| id       | INTEGER | Primary key                    |
| name     | TEXT    | NOT NULL UNIQUE                |
| category | TEXT    |                                |
| price    | REAL    | CHECK (price > 0)              |
| stock    | INTEGER | CHECK (stock >= 0)             |

**sales**
| Column       | Type    | Notes                                      |
|--------------|---------|--------------------------------------------|
| id           | INTEGER | Primary key                                |
| menu_item_id | INTEGER | Foreign key to menu_items                  |
| quantity     | INTEGER | CHECK (quantity > 0)                       |
| unit_price   | REAL    | Snapshot of price at time of sale          |
| total        | REAL    | quantity × unit_price                      |
| sale_date    | TEXT    | ISO date YYYY-MM-DD                        |

## Installation
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## How to Run
From the project root:
```bash
python -m src.main
```
The database file `food_vendor.db` is created automatically and seeded on first run.

## How to Run the Tests
```bash
pytest -v
```
Tests use temporary databases and never touch the real `food_vendor.db`.

## Design Decisions
- **Price snapshot**: each sale stores `unit_price` so changing a menu price later does not rewrite sales history.
- **Transaction for sales**: inserting the sale and reducing stock happen in one transaction; if either fails, both roll back.
- **Separation of SQL**: all SQL is confined to `database.py`; `main.py` only handles input and display.

## Limitations
- Single-user command-line only
- No multi-currency or tax support
- Deleting a menu item that has sales will fail (foreign key constraint)
- Dates must be entered as YYYY-MM-DD


## Demo
https://drive.google.com/file/d/1bke5YtzhOWFgJyM1q2pWWROLhHTlc5ls/view?usp=sharing
