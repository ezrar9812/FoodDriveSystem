# Changelog

A phase-by-phase record of how this project was built. Each phase was designed, implemented, and manually verified before moving to the next — see [`docs/developer_guide.md`](docs/developer_guide.md) for the architectural reasoning behind these decisions.

## Phase 1 — Database Design
- Designed a normalized 5-table SQLite schema: `categories`, `inventory`, `distributions`, `users`, `logs`
- Implemented `database/db_setup.py` with foreign key enforcement (`PRAGMA foreign_keys = ON`)
- Added `database/verify_db.py` as a standalone schema verification utility

## Phase 2 — Models (OOP)
- Implemented `FoodItem`, `Distribution`, `Category`, and `User` as `@dataclass` model classes
- Added behavior methods where intrinsic to the object: `FoodItem.is_low_stock()`, `FoodItem.is_expiring_soon()`, `User.is_admin()`

## Phase 3 — Controllers
- Implemented `InventoryController` (CRUD operations, parameterized queries)
- Implemented `CategoryController`
- Implemented `DistributionController.record_distribution()`, including the core business rule preventing inventory from going negative — enforced inside a single database transaction with rollback on failure
- Added `utils/exceptions.py` with a custom `InsufficientInventoryError`

## Phase 4 — GUI Shell
- Built the main application window (`main.py`) using CustomTkinter, dark mode by default
- Implemented sidebar navigation and frame-based screen routing (`show_screen()`)

## Phase 5 — Inventory Screen
- Built `InventoryView`: table display (`ttk.Treeview`, dark-themed) plus add/edit/delete form
- Added input validation with inline error messages and a confirmation dialog before deletion

## Phase 6 — Distribution Screen
- Built `DistributionView`: distribution recording form plus distribution history table
- Wired `InsufficientInventoryError` handling into the GUI with a clear error dialog
- Added `DistributionController.get_all_distributions()` (joined query for history display)

## Phase 7 — Analytics Dashboard
- Added `AnalyticsController` with aggregation queries: total inventory, most-distributed items, donations by month, inventory by category, low-stock and expiring-soon alerts
- Built `AnalyticsView` with Matplotlib charts (bar chart, pie chart) embedded via `FigureCanvasTkAgg`, plus alert panels

## Phase 8 — Reports
- Added `ReportController.export_inventory_to_excel()` using OpenPyXL, with styled headers and auto-fit column widths
- Added `ReportController.export_inventory_to_pdf()` using ReportLab
- Added `ReportController.print_inventory()` (Windows printing via `os.startfile`)
- Built `ReportView` with export/print buttons and native save dialogs

## Phase 9 — Logging & Error Handling
- Added `utils/logger.py`: centralized, app-wide logging to `logs/app.log`
- Wired logging calls into all controllers for key actions (add/update/delete/distribute/export)
- Added `FoodDriveApp.report_callback_exception()` — a global safety net catching unhandled GUI exceptions, logging them, and showing a friendly error dialog
- Added `LogController` writing a queryable audit trail to the `logs` database table

## Phase 10 — Documentation
- Wrote `README.md`, `docs/installation.md`, `docs/user_manual.md`, `docs/developer_guide.md`, `docs/database_schema.md`, and `docs/uml_class_diagram.md`
- Documented the database schema and model relationships with Mermaid ERD and class diagrams

## Phase 11 — GitHub Polish
- Added `requirements.txt`, `.gitignore`, and `LICENSE` (MIT)
- Added application screenshots to `docs/screenshots/`