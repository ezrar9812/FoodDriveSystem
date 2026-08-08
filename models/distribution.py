"""
models/distribution.py

Defines the Distribution class, which represents a single row
from the 'distributions' table — one instance of food being
given out from inventory.
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Distribution:
    """
    Represents one recorded distribution event.

    Attributes:
        item_id: ID of the FoodItem that was distributed.
        quantity_distributed: How much was given out.
        date_distributed: When the distribution happened.
        recipient: Optional description of who received it.
        user_id: ID of the user/volunteer who recorded this.
        distribution_id: Unique database ID (None if not yet saved).
    """

    item_id: int
    quantity_distributed: int
    date_distributed: Optional[date] = None
    recipient: Optional[str] = None
    user_id: Optional[int] = None
    distribution_id: Optional[int] = None

    def __str__(self) -> str:
        """Human-readable summary of this distribution event."""
        recipient_text = self.recipient if self.recipient else "unspecified recipient"
        return f"{self.quantity_distributed} unit(s) of item #{self.item_id} → {recipient_text}"
        