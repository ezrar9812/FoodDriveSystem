"""
models/user.py

Defines the User class, representing a single row
from the 'users' table.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """
    Represents a person using the system (volunteer or admin).

    Attributes:
        username: The user's login/display name.
        role: The user's role, e.g. "volunteer" or "admin".
        user_id: Unique database ID (None if not yet saved).
    """

    username: str
    role: str = "volunteer"
    user_id: Optional[int] = None

    def is_admin(self) -> bool:
        """Return True if this user has the 'admin' role."""
        return self.role == "admin"

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"
        