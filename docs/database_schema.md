# Database Schema

The application uses a normalized SQLite database with five tables: `categories`, `inventory`, `distributions`, `users`, and `logs`.

## Entity-Relationship Diagram

```mermaid
erDiagram
  CATEGORIES ||--o{ INVENTORY : groups
  INVENTORY ||--o{ DISTRIBUTIONS : "is distributed as"
  USERS ||--o{ DISTRIBUTIONS : records
  USERS ||--o{ LOGS : performs

  CATEGORIES {
    int category_id PK
    string name
  }
  INVENTORY {
    int item_id PK
    string name
    int category_id FK
    int quantity
    string unit
    date expiration_date
    date date_added
  }
  DISTRIBUTIONS {
    int distribution_id PK
    int item_id FK
    int quantity_distributed
    date date_distributed
    string recipient
    int user_id FK
  }
  USERS {
    int user_id PK
    string username
    string role
  }
  LOGS {
    int log_id PK
    int user_id FK
    string action
    datetime timestamp
    string details
  }
```

*(This diagram renders automatically on GitHub. If viewing elsewhere, paste the code block into the [Mermaid Live Editor](https://mermaid.live).)*

## Tables

### `categories`

Stores food categories (e.g. "Canned Goods," "Produce," "Dairy") as their own table rather than a text field on `inventory`, so a typo in a category name can't silently create a duplicate, uncategorized group.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `category_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier |
| `name` | TEXT | NOT NULL, UNIQUE | Category display name |

### `inventory`

The core table — one row per distinct food item currently tracked.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `item_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier |
| `name` | TEXT | NOT NULL | Item name, e.g. "Canned Corn" |
| `category_id` | INTEGER | FOREIGN KEY → `categories.category_id` | Which category this item belongs to |
| `quantity` | INTEGER | NOT NULL, DEFAULT 0 | Current amount in stock |
| `unit` | TEXT | NOT NULL | Unit of measurement, e.g. "cans," "lbs" |
| `expiration_date` | TEXT | nullable | ISO date string (`YYYY-MM-DD`); NULL if the item doesn't expire |
| `date_added` | TEXT | NOT NULL, DEFAULT today | ISO date string of when the item was first added |

### `distributions`

A log of every distribution event — **not** just a decrement of `inventory.quantity`. Keeping distributions as their own table preserves history, which is what makes the Analytics Dashboard's "most distributed items" and distribution history table possible.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `distribution_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier |
| `item_id` | INTEGER | FOREIGN KEY → `inventory.item_id` | Which item was distributed |
| `quantity_distributed` | INTEGER | NOT NULL | Amount given out |
| `date_distributed` | TEXT | NOT NULL, DEFAULT today | ISO date string |
| `recipient` | TEXT | nullable | Optional description of who received it |
| `user_id` | INTEGER | FOREIGN KEY → `users.user_id` | Who recorded the distribution |

### `users`

People who use the system — currently used to attribute distributions and log entries; a login screen tied to this table is listed as a future improvement.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `user_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier |
| `username` | TEXT | NOT NULL, UNIQUE | Login/display name |
| `role` | TEXT | NOT NULL, DEFAULT 'volunteer' | e.g. "volunteer" or "admin" |

### `logs`

A queryable audit trail of actions taken in the system — separate from the file-based technical logging in `logs/app.log` (see [Developer Documentation](developer_guide.md#two-separate-logging-systems)).

| Column | Type | Constraints | Description |
|---|---|---|---|
| `log_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier |
| `user_id` | INTEGER | FOREIGN KEY → `users.user_id` | Who performed the action |
| `action` | TEXT | NOT NULL | Short description, e.g. "Added inventory item" |
| `timestamp` | TEXT | NOT NULL, DEFAULT now | ISO datetime string |
| `details` | TEXT | nullable | Longer description with specifics |

## Design Decisions

**Foreign key enforcement is turned on explicitly.** SQLite does not enforce foreign key constraints by default — `database/db_setup.py`'s `get_connection()` runs `PRAGMA foreign_keys = ON;` on every connection, so the relationships shown in the ERD above are actually enforced by the database itself, not just documented as intent.

**Dates are stored as ISO-format text (`YYYY-MM-DD`), not a native date type.** SQLite has no dedicated date/time column type — storing dates as ISO 8601 text strings is the standard convention, since it sorts correctly as plain text and converts cleanly to and from Python's `datetime.date` objects.

**`distributions` is a log, not a mutation.** The alternative design — just decrementing `inventory.quantity` directly with no separate record — would be simpler, but would make it impossible to answer questions like "what were our most-distributed items this month," since no history would exist. The extra table is a deliberate tradeoff of a small amount of complexity for a large amount of analytical capability.

## Known Limitation

The schema currently has no dedicated "donation event" log — `inventory.quantity` reflects *current* stock only. This means the Analytics Dashboard's "donations by month" metric is approximated from `date_added` and current quantity, and will undercount items that have since been partially distributed. See [Known Limitations](../README.md#known-limitations) in the README for the full list.