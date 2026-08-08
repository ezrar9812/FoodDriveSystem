"""
controllers/inventory_controller.py

Handles all business logic for managing inventory: adding,
editing, deleting, searching, and retrieving FoodItem records.
This is the only layer that should write SQL for inventory —
the GUI and other code should call these methods instead.
"""
from utils.logger import get_logger
from controllers.log_controller import LogController
logger = get_logger(__name__)
import sqlite3
from datetime import date, datetime
from typing import List, Optional

from database.db_setup import get_connection
from models.food_item import FoodItem


class InventoryController:
    """Provides CRUD operations for the 'inventory' table."""

    def __init__(self) -> None:
        self.log_controller = LogController()

    def add_item(self, item: FoodItem) -> FoodItem:
        """
        Insert a new FoodItem into the database.

        Args:
            item: A FoodItem with no item_id set yet.

        Returns:
            The same FoodItem, updated with the item_id
            assigned by the database.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO inventory
                    (name, category_id, quantity, unit, expiration_date, date_added)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    item.name,
                    item.category_id,
                    item.quantity,
                    item.unit,
                    item.expiration_date.isoformat() if item.expiration_date else None,
                    (item.date_added or date.today()).isoformat(),
                ),
            )
            connection.commit()
            # lastrowid gives us the AUTOINCREMENT id SQLite just assigned.
            item.item_id = cursor.lastrowid
            logger.info(f"Added inventory item: {item.name} (id={item.item_id}, qty={item.quantity})")
            self.log_controller.log_action(
                action="Added inventory item",
                details=f"{item.name} (qty={item.quantity} {item.unit})",
            )
            return item
        finally:
            connection.close()

    def update_item(self, item: FoodItem) -> None:
        """
        Update an existing inventory row to match the given FoodItem.

        Args:
            item: A FoodItem with item_id set (must already exist
                in the database).

        Raises:
            ValueError: If item.item_id is None.
        """
        if item.item_id is None:
            raise ValueError("Cannot update a FoodItem with no item_id.")

        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE inventory
                SET name = ?, category_id = ?, quantity = ?,
                    unit = ?, expiration_date = ?
                WHERE item_id = ?
                """,
                (
                    item.name,
                    item.category_id,
                    item.quantity,
                    item.unit,
                    item.expiration_date.isoformat() if item.expiration_date else None,
                    item.item_id,
                ),
            )
            connection.commit()

            logger.info(f"Updated inventory item id={item.item_id}: {item.name}")
            self.log_controller.log_action(
                action="Updated inventory item",
                details=f"{item.name} (id={item.item_id})",
            )
        finally:
            connection.close()

    def delete_item(self, item_id: int) -> None:
        """
        Delete an inventory row by its item_id.

        Args:
            item_id: The database ID of the item to delete.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM inventory WHERE item_id = ?", (item_id,))
            connection.commit()
            logger.info(f"Deleted inventory item id={item_id}")
        finally:
            connection.close()

    def get_all_items(self, sort_by: str = "name") -> List[FoodItem]:
        """
        Retrieve every inventory item, sorted by a given column.

        Args:
            sort_by: Column to sort by. Restricted to a safe
                allowlist to prevent SQL injection.

        Returns:
            A list of FoodItem objects.
        """
        allowed_columns = {"name", "quantity", "expiration_date", "date_added"}
        if sort_by not in allowed_columns:
            sort_by = "name"

        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(f"SELECT * FROM inventory ORDER BY {sort_by}")
            rows = cursor.fetchall()
            return [self._row_to_food_item(row) for row in rows]
        finally:
            connection.close()

    def search_items(self, keyword: str) -> List[FoodItem]:
        """
        Search inventory items by name (case-insensitive, partial match).

        Args:
            keyword: Text to search for within item names.

        Returns:
            A list of matching FoodItem objects.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT * FROM inventory WHERE name LIKE ? ORDER BY name",
                (f"%{keyword}%",),
            )
            rows = cursor.fetchall()
            return [self._row_to_food_item(row) for row in rows]
        finally:
            connection.close()

    def _row_to_food_item(self, row: tuple) -> FoodItem:
        """
        Convert a raw database row (a tuple) into a FoodItem object.

        This centralizes the "which column is which position"
        knowledge in one place, so it only needs updating here
        if the table structure ever changes.
        """
        (item_id, name, category_id, quantity, unit,
         expiration_date, date_added) = row

        return FoodItem(
            item_id=item_id,
            name=name,
            category_id=category_id,
            quantity=quantity,
            unit=unit,
            expiration_date=(
                datetime.strptime(expiration_date, "%Y-%m-%d").date()
                if expiration_date else None
            ),
            date_added=(
                datetime.strptime(date_added, "%Y-%m-%d").date()
                if date_added else None
            ),
        )
        