Developer Documentation

This document explains the architecture, design decisions, and conventions behind the Smart Food Drive Inventory & Distribution Management System, for anyone extending or maintaining the codebase.

Architecture Overview

The application follows a layered architecture with four distinct layers, each with a single responsibility:

┌─────────────────────────────────────┐
│              views/                  │  GUI screens (CustomTkinter)
│  InventoryView, DistributionView,    │  - Builds widgets, reads form input
│  AnalyticsView, ReportView           │  - Calls controllers, displays results
└──────────────────┬────────────────────┘
                   │ calls
┌──────────────────▼────────────────────┐
│           controllers/               │  Business logic
│  InventoryController,                │  - Validation, transactions
│  DistributionController,             │  - The negative-inventory rule
│  AnalyticsController,                │  - Aggregation queries
│  ReportController, LogController     │  - Report generation
└──────────────────┬────────────────────┘
                   │ uses
┌──────────────────▼────────────────────┐
│    models/          │   database/    │  Data + storage
│  FoodItem,          │  db_setup.py   │  - Plain data classes
│  Distribution,      │  get_connection│  - SQLite connection handling
│  Category, User     │                │
└─────────────────────────────────────┘

The rule that makes this work: each layer only calls the layer directly below it.

views/ never writes SQL — only calls controller methods.
controllers/ never builds GUI widgets — only returns data or raises exceptions.
models/ are plain data containers (@dataclass) with no database awareness — they don't know how to save themselves.

This separation is why the entire backend was built and manually verified from the Python shell (Phases 1–3) before any GUI code existed — each layer can be tested independently of the ones above it.

Key Design Decisions
Why SQLite with raw SQL instead of an ORM

For a project at this scale, raw SQL via Python's built-in sqlite3 module keeps the codebase dependency-light and every query fully visible and explainable — there's no hidden query generation to reason about. All SQL is parameterized (? placeholders) to prevent SQL injection; no user input is ever interpolated directly into a query string.

Why @dataclass for models

Model classes (FoodItem, Distribution, Category, User) use Python's @dataclass decorator rather than hand-written __init__ methods. This keeps the models focused purely on what data they hold, with type-hinted fields serving as both documentation and functional constraints on what @dataclass generates.

Only FoodItem and User have behavior methods (is_low_stock(), is_expiring_soon(), is_admin()) — added deliberately, only where a check is intrinsic to what the object is. Distribution and Category are intentionally left as plain data holders; logic that spans multiple models (like comparing a distribution against current stock) lives in the controller layer instead.

Why the negative-inventory rule lives in DistributionController, not a model

Preventing distribution from exceeding current stock requires comparing two things: a Distribution request and the current FoodItem quantity. Since this rule spans two models rather than belonging to either one alone, it's implemented in DistributionController.record_distribution(), inside a single database transaction:

python
connection = get_connection()
try:
    # 1. Read current quantity
    # 2. Compare against requested amount — raise InsufficientInventoryError if insufficient
    # 3. Insert the distribution record
    # 4. Update inventory quantity
    connection.commit()  # Only commits if all steps succeeded
except Exception:
    connection.rollback()  # Undo everything if any step failed
    raise
finally:
    connection.close()

This guarantees the database is never left in a half-updated state (a distribution recorded without inventory actually decreasing, or vice versa).

Custom exceptions

utils/exceptions.py defines InsufficientInventoryError, a domain-specific exception rather than a generic ValueError. This lets calling code (the GUI layer) catch this specific, expected business-rule rejection separately from unexpected bugs:

python
try:
    distribution_controller.record_distribution(distribution)
except InsufficientInventoryError as error:
    messagebox.showerror("Not Enough Stock", str(error))
Two separate logging systems

The project deliberately maintains two distinct logs for two distinct audiences:

	utils/logger.py → logs/app.log	LogController → logs table
Audience	Developer, debugging	Potential future user-facing audit view
Content	Technical detail, full tracebacks	Human-readable action summaries
Format	Plain text file	Queryable SQL rows

Both are written from the same controller methods (e.g. InventoryController.add_item()), but they serve different purposes and should not be merged into one system.

GUI error safety net

FoodDriveApp.report_callback_exception() in main.py overrides Tkinter's default exception handling for GUI callbacks (button clicks, etc.). Any unhandled exception is logged with a full traceback and shown to the user as a friendly dialog, rather than crashing silently or printing only to a console the end user likely isn't watching.

Project Structure Reference
FoodDriveSystem/
├── main.py                     # App entry point, window shell, screen routing
├── database/
│   ├── db_setup.py             # get_connection(), initialize_database()
│   └── verify_db.py            # Standalone schema verification script
├── models/
│   ├── food_item.py            # FoodItem — is_low_stock(), is_expiring_soon()
│   ├── distribution.py         # Distribution
│   ├── category.py             # Category
│   └── user.py                 # User — is_admin()
├── controllers/
│   ├── inventory_controller.py     # Inventory CRUD
│   ├── distribution_controller.py  # Distribution recording + negative-inventory rule
│   ├── category_controller.py      # Category CRUD
│   ├── analytics_controller.py     # Aggregation queries for the dashboard
│   ├── report_controller.py        # Excel/PDF export, printing
│   └── log_controller.py           # Audit-trail writes to the logs table
├── views/
│   ├── inventory_view.py       # Inventory screen (table + form)
│   ├── distribution_view.py    # Distribution screen (form + history)
│   ├── analytics_view.py       # Dashboard (Matplotlib charts + alerts)
│   └── report_view.py          # Export/print buttons
└── utils/
    ├── exceptions.py           # InsufficientInventoryError
    └── logger.py                # get_logger()
How to Add a New Feature

As an example, here's the pattern for adding a new piece of functionality — say, a "notes" field on inventory items:

Database: add the column in db_setup.py's CREATE TABLE statement (and handle migrating any existing food_drive.db, since CREATE TABLE IF NOT EXISTS won't alter an existing table).
Model: add the field to FoodItem in models/food_item.py.
Controller: update InventoryController.add_item(), update_item(), and _row_to_food_item() in inventory_controller.py to read/write the new field.
View: add a form field in InventoryView._build_form(), and read it in _validate_and_build_item().

This order — database → model → controller → view — mirrors how the whole project was originally built, and is the safest order for adding anything new: each layer only needs the one below it to already be correct.

Running Verification Scripts
python database/verify_db.py — confirms the schema (tables + columns) matches expectations after any database changes.
Style Conventions
Type hints on all function signatures
Docstrings on every class and public method (Google-style: Args: / Returns: / Raises:)
Private helper methods prefixed with _ (e.g. _row_to_food_item)
Parameterized SQL only — never string-interpolated queries
Every controller method that writes to the database wraps its connection in try/finally (or try/except/finally for multi-step transactions) to guarantee connection.close() always runs