"""
controllers/log_controller.py

Writes entries to the 'logs' table — a queryable, user-facing
audit trail, distinct from the file-based technical logging
in utils/logger.py.
"""

from datetime import datetime
from typing import Optional

from database.db_setup import get_connection


class LogController:
    """Handles writing audit-trail entries to the 'logs' table."""

    def log_action(self, action: str, details: str = "", user_id: Optional[int] = None) -> None:
        """
        Insert one audit-log entry.

        Args:
            action: Short description of what happened, e.g.
                "Added inventory item" or "Recorded distribution".
            details: Optional longer description with specifics.
            user_id: ID of the user who performed the action, if known.
        """
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO logs (user_id, action, timestamp, details)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, action, datetime.now().isoformat(), details),
            )
            connection.commit()
        finally:
            connection.close()