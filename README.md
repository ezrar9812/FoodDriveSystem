# Smart Food Drive Inventory & Distribution Management System

A modern desktop application that helps food banks and food drives manage donated food inventory — tracking what's in stock, recording distributions, and surfacing the analytics that matter (low-stock alerts, expiring items, donation trends) through a clean, dark-mode interface.

Built in Python with a layered architecture (database → models → controllers → views) to keep business logic testable and independent of the GUI.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

---

## Table of Contents

- [Why This Project](#why-this-project)
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Database Schema](#database-schema)
- [Known Limitations](#known-limitations)
- [Future Improvements](#future-improvements)
- [Documentation](#documentation)
- [License](#license)

---

## Why This Project

Small food pantries and food drives often track inventory with spreadsheets or paper logs — which makes it hard to know what's running low, what's about to expire, or how much has actually been distributed over time. This project is a self-contained desktop tool that solves that problem: no server, no internet connection required, no ongoing cost — just a single application a volunteer coordinator can run on a donated laptop.

## Features

**Inventory Management**
- Add, edit, delete, search, and sort inventory items
- Category organization, expiration date tracking, quantity management

**Distribution Tracking**
- Record food distributed to recipients
- Inventory updates automatically — with a hard rule preventing distribution from ever taking quantity negative

**Analytics Dashboard**
- Live totals, most-distributed items (bar chart), inventory by category (pie chart)
- Low-stock and expiring-soon alerts

**Reports**
- Export inventory to Excel (`.xlsx`) with formatted headers
- Export inventory to PDF with a clean, printable layout
- Print directly to the system's default printer

**Reliability**
- Input validation on every form, with clear inline error messages
- Confirmation dialogs before destructive actions (deletes)
- Application-wide error logging (`logs/app.log`) plus a database-backed audit trail (`logs` table) recording every add/edit/delete/distribution

## Screenshots

*(Add screenshots here once available — e.g. the Inventory screen, Analytics dashboard, and an export dialog. Drag image files into this section on GitHub, or reference them like:)*

```markdown
![Inventory Screen](docs/screenshots/inventory.png)
![Analytics Dashboard](docs/screenshots/analytics.png)
```

## Tech Stack

| Purpose | Library |
|---|---|
| GUI framework | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) |
| Database | SQLite (via Python's built-in `sqlite3`) |
| Charts | [Matplotlib](https://matplotlib.org/) |
| Excel export | [OpenPyXL](https://openpyxl.readthedocs.io/) |
| PDF export | [ReportLab](https://www.reportlab.com/) |
| Images/icons | [Pillow](https://python-pillow.org/) |
| Version control | Git |

## Architecture

The application follows a layered architecture, keeping each concern isolated and independently testable:Every layer only talks to the one directly below it — the GUI never writes SQL, and controllers never know how data gets displayed. This means the entire backend (database, models, and business logic) was built and verified from the command line, without a single line of GUI code, before any screen was built.

## Getting Started

### Prerequisites
- Python 3.10 or newer
- pip

### Installation

```bash
git clone https://github.com/<your-username>/FoodDriveSystem.git
cd FoodDriveSystem
pip install -r requirements.txt
```

### Running the application

```bash
python main.py
```

The database is created automatically on first launch — no manual setup required.

See [`docs/installation.md`](docs/installation.md) for a more detailed walkthrough.

## Project Structure
## Database Schema

SQLite database with five normalized tables: `categories`, `inventory`, `distributions`, `users`, and `logs`. Full details, including the entity-relationship diagram, are in [`docs/database_schema.md`](docs/database_schema.md).

## Known Limitations

- **"Donations by month" is an approximation.** Since the schema tracks current inventory quantity rather than a separate donation-event log, monthly donation totals are based on `date_added` and current quantity — this undercounts items that have since been partially distributed.
- **Printing uses `os.startfile(..., "print")`, which is Windows-only.** A cross-platform release would need a per-OS printing strategy (e.g. CUPS on macOS/Linux).
- **Single-user assumption.** The `users` table exists and distributions/logs are attributed to a `user_id`, but there is currently no login screen — the app doesn't yet enforce which user is active.

## Future Improvements

- User login/authentication tied to the existing `users` table and `role` field
- Barcode scanning for faster inventory entry
- Cloud sync / multi-device support
- Cross-platform printing
- Historical donation-event logging (separate from current inventory quantity)

## Documentation

- [Installation Guide](docs/installation.md)
- [User Manual](docs/user_manual.md)
- [Developer Documentation](docs/developer_guide.md)
- [Database Schema](docs/database_schema.md)

## License

This project is licensed under the MIT License — see [`LICENSE`](LICENSE) for details.

---

*Built as a portfolio project demonstrating software architecture, database design, and full-stack desktop application development.*