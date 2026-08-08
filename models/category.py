"""
models/category.py

Defines the Category class, representing a single row
from the 'categories' table.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Category:
    """
    Represents a food category, e.g. "Canned Goods" or "Produce".

    Attributes:
        name: The category's display name.
        category_id: Unique database ID (None if not yet saved).
    """

    name: str
    category_id: Optional[int] = None

    def __str__(self) -> str:
        return self.name
        