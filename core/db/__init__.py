"""Database abstraction layer for WPStore.

Allows switching between different database backends (Firestore, PostgreSQL, MySQL, etc.)
without changing application code.
"""

from .base import BaseRepository, get_db_client
from .config import DB_CONFIG, get_database_backend

__all__ = [
    "BaseRepository",
    "get_db_client",
    "DB_CONFIG",
    "get_database_backend",
]
