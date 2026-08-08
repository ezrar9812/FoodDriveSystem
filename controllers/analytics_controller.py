"""
controllers/analytics_controller.py

Provides aggregated data for the Analytics Dashboard: totals,
most-distributed items, monthly trends, category breakdowns,
and low-stock / expiring-soon alerts.
"""

from datetime import date, datetime, timedelta

from database.db_setup import get_connection


class AnalyticsController:
    """Runs aggregation queries against inventory and distributions."""

    def get_total_inventory_count(self) -> int:
        """Return the sum of quantity across all inventory items."""
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT COALESCE(SUM(quantity), 0) FROM inventory")
            return cursor.fetchone()[0]
        finally:
            connection.close()

    def get_most_distributed_items(self, limit: int = 5) -> list[dict]:
        """
        Return the top N items by total quantity distributed.

        Returns:
            A list of dicts: {"name": str, "total_distributed": int}
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT i.name, SUM(d.quantity_distributed) AS total
                FROM distributions d
                JOIN inventory i ON d.item_id = i.item_id
                GROUP BY i.name
                ORDER BY total DESC
                LIMIT ?
                """,
                (limit,),
            )
            return [
                {"name": row[0], "total_distributed": row[1]}
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def get_donations_by_month(self) -> list[dict]:
        """
        Return total quantity added per month, based on date_added.

        Returns:
            A list of dicts: {"month": "YYYY-MM", "total_added": int},
            sorted chronologically.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT strftime('%Y-%m', date_added) AS month, SUM(quantity)
                FROM inventory
                GROUP BY month
                ORDER BY month
                """
            )
            return [
                {"month": row[0], "total_added": row[1]}
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def get_inventory_by_category(self) -> list[dict]:
        """
        Return current inventory quantity grouped by category.

        Returns:
            A list of dicts: {"category": str, "total_quantity": int}
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT c.name, SUM(i.quantity)
                FROM inventory i
                JOIN categories c ON i.category_id = c.category_id
                GROUP BY c.name
                ORDER BY c.name
                """
            )
            return [
                {"category": row[0], "total_quantity": row[1]}
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def get_low_stock_items(self, threshold: int = 5) -> list[dict]:
        """
        Return items at or below the given quantity threshold.

        Args:
            threshold: Quantity level considered "low."
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT name, quantity FROM inventory WHERE quantity <= ? ORDER BY quantity",
                (threshold,),
            )
            return [{"name": row[0], "quantity": row[1]} for row in cursor.fetchall()]
        finally:
            connection.close()

    def get_expiring_soon_items(self, days: int = 7) -> list[dict]:
        """
        Return items expiring within the given number of days.

        Args:
            days: How many days ahead counts as "soon."
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cutoff = (date.today() + timedelta(days=days)).isoformat()
            today = date.today().isoformat()
            cursor.execute(
                """
                SELECT name, expiration_date FROM inventory
                WHERE expiration_date IS NOT NULL
                  AND expiration_date BETWEEN ? AND ?
                ORDER BY expiration_date
                """,
                (today, cutoff),
            )
            return [{"name": row[0], "expiration_date": row[1]} for row in cursor.fetchall()]
        finally:
            connection.close()