"""
controllers/category_controller.py

Handles business logic for managing food categories.
"""

from typing import List

from database.db_setup import get_connection
from models.category import Category


class CategoryController:
    """Provides CRUD operations for the 'categories' table."""

    def add_category(self, category: Category) -> Category:
        """
        Insert a new category into the database.

        Args:
            category: A Category with no category_id set yet.

        Returns:
            The same Category, updated with its assigned category_id.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO categories (name) VALUES (?)",
                (category.name,),
            )
            connection.commit()
            category.category_id = cursor.lastrowid
            return category
        finally:
            connection.close()

    def get_all_categories(self) -> List[Category]:
        """Retrieve every category, sorted alphabetically by name."""
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT category_id, name FROM categories ORDER BY name")
            rows = cursor.fetchall()
            return [Category(category_id=row[0], name=row[1]) for row in rows]
        finally:
            connection.close()
            