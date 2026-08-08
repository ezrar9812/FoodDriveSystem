"""
models/food_item.py

Defines the FoodItem class, which represents a single row
from the 'inventory' table as a Python object.
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class FoodItem:
    """
    Represents one item of food in inventory.

    Attributes:
        item_id: Unique database ID (None if not yet saved).
        name: Name of the food item, e.g. "Canned Corn".
        category_id: ID of the category this item belongs to.
        quantity: Current amount in stock.
        unit: Unit of measurement, e.g. "cans", "lbs".
        expiration_date: When the item expires (optional).
        date_added: When the item was added to inventory.
    """

    name: str
    category_id: int
    quantity: int
    unit: str
    expiration_date: Optional[date] = None
    date_added: Optional[date] = None
    item_id: Optional[int] = None

    def is_low_stock(self, threshold: int = 5) -> bool:
        """
        Return True if quantity is at or below the given threshold.

        Args:
            threshold: The quantity level considered "low." Defaults to 5.
        """
        return self.quantity <= threshold

    def is_expiring_soon(self, days: int = 7) -> bool:
        """
        Return True if the item expires within the given number
        of days from today. Returns False if there is no
        expiration date set.

        Args:
            days: How many days ahead counts as "soon." Defaults to 7.
        """
        if self.expiration_date is None:
            return False

        days_remaining = (self.expiration_date - date.today()).days
        return 0 <= days_remaining <= days

    def __str__(self) -> str:
        """Human-readable summary, e.g. for printing to a console."""
        return f"{self.name}: {self.quantity} {self.unit}"