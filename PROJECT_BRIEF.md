# Project Brief — Week 13: Food Vendor Sales Log

## Problem
A small food vendor needs a simple way to track menu items, stock levels, and daily sales without rewriting history when prices change.

## Solution
A command-line Python application backed by SQLite that:
- Manages menu items (add, update, remove, list)
- Records sales while checking stock and storing a price snapshot
- Provides daily summaries, low-stock alerts, and CSV export
- Uses clear separation: SQL only in `database.py`, business rules in `services.py`, models with validation, menu/UI only in `main.py`

## Requirements Summary
- Two tables: `menu_items` and `sales` (with unit_price stored on each sale)
- Dates stored as ISO text (YYYY-MM-DD)
- Transactions so stock and sales stay consistent
- Logging to `app.log`
- Pytest suite using temporary databases
- README and USER_GUIDE documentation

## Design Decisions
1. **Price snapshot**: `unit_price` is stored on every sale so later menu price changes do not alter past revenue figures.
2. **Transaction for sales**: insert sale + reduce stock happen in one transaction; either both succeed or both roll back.
3. **Separation of concerns**: no SQL in `main.py` or `services.py`; models validate input; logging is centralized.

## Deliverables
- Working app runnable with `python -m src.main`
- Passing tests (`pytest -v`)
- Documentation and screenshots (screenshots/reports folders provided)
