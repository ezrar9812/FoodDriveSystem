"""
utils/exceptions.py

Custom exception types used across the application, so calling
code can catch specific, meaningful errors instead of generic ones.
"""


class InsufficientInventoryError(Exception):
    """Raised when a distribution would reduce inventory below zero."""
    pass
    