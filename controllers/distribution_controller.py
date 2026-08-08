"""
controllers/distribution_controller.py

Handles recording distributions, including the rule that
inventory can never go negative.
"""

from datetime import date

from controllers.log_controller import LogController
from database.db_setup import get_connection
from models.distribution import Distribution
from utils.exceptions import InsufficientInventoryError
from utils.logger import get_logger

logger = get_logger(__name__)


class DistributionController:
    """Provides operations for recording and retrieving food distributions."""

    def __init__(self) -> None:
        self.log_controller = LogController()

    def record_distribution(self, distribution: Distribution) -> Distribution:
        """
        Record a distribution, decreasing inventory accordingly.

        Both the insert and the inventory update happen inside a
        single transaction: if anything fails partway through,
        the whole operation is rolled back so the database never
        ends up in a half-updated state.

        Args:
            distribution: A Distribution with no distribution_id set.

        Returns:
            The same Distribution, updated with its assigned
            distribution_id.

        Raises:
            InsufficientInventoryError: If quantity_distributed
                exceeds the item's current quantity in stock.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT quantity, name FROM inventory WHERE item_id = ?",
                (distribution.item_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError(f"No inventory item with item_id={distribution.item_id}")

            current_quantity, item_name = row

            if distribution.quantity_distributed > current_quantity:
                logger.warning(
                    f"Rejected distribution: requested {distribution.quantity_distributed} "
                    f"of item_id={distribution.item_id}, only {current_quantity} in stock"
                )
                raise InsufficientInventoryError(
                    f"Cannot distribute {distribution.quantity_distributed} "
                    f"{item_name}: only {current_quantity} in stock."
                )

            cursor.execute(
                """
                INSERT INTO distributions
                    (item_id, quantity_distributed, date_distributed, recipient, user_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    distribution.item_id,
                    distribution.quantity_distributed,
                    (distribution.date_distributed or date.today()).isoformat(),
                    distribution.recipient,
                    distribution.user_id,
                ),
            )
            distribution.distribution_id = cursor.lastrowid

            new_quantity = current_quantity - distribution.quantity_distributed
            cursor.execute(
                "UPDATE inventory SET quantity = ? WHERE item_id = ?",
                (new_quantity, distribution.item_id),
            )

            connection.commit()

            logger.info(
                f"Recorded distribution: {distribution.quantity_distributed} of "
                f"item_id={distribution.item_id} to {distribution.recipient or 'unspecified'}"
            )
            self.log_controller.log_action(
                action="Recorded distribution",
                details=f"{distribution.quantity_distributed} of {item_name} "
                        f"to {distribution.recipient or 'unspecified'}",
            )

            return distribution

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_all_distributions(self) -> list[dict]:
        """
        Retrieve all distribution records, joined with the item
        name for display purposes.

        Returns:
            A list of dicts, each with: distribution_id, item_name,
            quantity_distributed, date_distributed, recipient.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT d.distribution_id, i.name, d.quantity_distributed,
                       d.date_distributed, d.recipient
                FROM distributions d
                JOIN inventory i ON d.item_id = i.item_id
                ORDER BY d.date_distributed DESC
                """
            )
            rows = cursor.fetchall()
            return [
                {
                    "distribution_id": row[0],
                    "item_name": row[1],
                    "quantity_distributed": row[2],
                    "date_distributed": row[3],
                    "recipient": row[4] or "—",
                }
                for row in rows
            ]
        finally:
            connection.close()