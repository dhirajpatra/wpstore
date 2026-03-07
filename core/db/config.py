"""Database configuration and backend selection.

Configure which database backend to use and manage global database client instances.
"""

import os
from typing import Optional

# Database backend configuration
DB_CONFIG = {
    "BACKEND": os.environ.get(
        "DB_BACKEND", "firestore"
    ),  # 'firestore', 'postgresql', 'mysql', 'sqlite'
    "FIRESTORE": {
        "PROJECT_ID": os.environ.get("FIRESTORE_PROJECT_ID", ""),
        "CREDENTIALS_PATH": os.environ.get("FIRESTORE_CREDENTIALS_PATH", ""),
    },
    "POSTGRESQL": {
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        "USER": os.environ.get("POSTGRES_USER", "postgres"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
        "DATABASE": os.environ.get("POSTGRES_DATABASE", "wpstore"),
    },
    "MYSQL": {
        "HOST": os.environ.get("MYSQL_HOST", "localhost"),
        "PORT": os.environ.get("MYSQL_PORT", "3306"),
        "USER": os.environ.get("MYSQL_USER", "root"),
        "PASSWORD": os.environ.get("MYSQL_PASSWORD", ""),
        "DATABASE": os.environ.get("MYSQL_DATABASE", "wpstore"),
    },
    "SQLITE": {
        "DATABASE": os.environ.get("SQLITE_DATABASE", "db.sqlite3"),
    },
}

# Global database client instance
_db_client = None
_database_backend = None


class DatabaseBackend:
    """Abstract database backend class."""

    def __init__(self, config: dict):
        self.config = config
        self.client = None

    def get_client(self):
        """Get or initialize the database client."""
        if self.client is None:
            self.client = self._initialize_client()
        return self.client

    def _initialize_client(self):
        """Initialize the database client. Override in subclasses."""
        raise NotImplementedError


class FirestoreBackend(DatabaseBackend):
    """Firestore database backend."""

    def _initialize_client(self):
        try:
            import firebase_admin
            from firebase_admin import credentials, firestore
        except ImportError:
            raise ImportError(
                "firebase-admin is required for Firestore backend. "
                "Install it with: pip install firebase-admin"
            )

        # Initialize Firebase if not already done
        if not firebase_admin._apps:
            if self.config.get("CREDENTIALS_PATH"):
                cred = credentials.Certificate(self.config["CREDENTIALS_PATH"])
                firebase_admin.initialize_app(cred)
            else:
                # Use default credentials (for Google Cloud environments)
                firebase_admin.initialize_app()

        return firestore.client()


class PostgresBackend(DatabaseBackend):
    """PostgreSQL database backend."""

    def _initialize_client(self):
        try:
            import psycopg2
        except ImportError:
            raise ImportError(
                "psycopg2 is required for PostgreSQL backend. "
                "Install it with: pip install psycopg2-binary"
            )

        return psycopg2.connect(
            host=self.config["HOST"],
            port=self.config["PORT"],
            user=self.config["USER"],
            password=self.config["PASSWORD"],
            database=self.config["DATABASE"],
        )


class MySQLBackend(DatabaseBackend):
    """MySQL database backend."""

    def _initialize_client(self):
        try:
            import mysql.connector
        except ImportError:
            raise ImportError(
                "mysql-connector-python is required for MySQL backend. "
                "Install it with: pip install mysql-connector-python"
            )

        return mysql.connector.connect(
            host=self.config["HOST"],
            port=self.config["PORT"],
            user=self.config["USER"],
            password=self.config["PASSWORD"],
            database=self.config["DATABASE"],
        )


class SQLiteBackend(DatabaseBackend):
    """SQLite database backend (for development/testing)."""

    def _initialize_client(self):
        try:
            import sqlite3
        except ImportError:
            raise ImportError(
                "sqlite3 is required for SQLite backend (standard library)"
            )

        return sqlite3.connect(self.config["DATABASE"])


BACKEND_MAPPING = {
    "firestore": FirestoreBackend,
    "postgresql": PostgresBackend,
    "postgres": PostgresBackend,
    "mysql": MySQLBackend,
    "sqlite": SQLiteBackend,
}


def get_database_backend(backend_name: Optional[str] = None) -> DatabaseBackend:
    """Get the configured database backend.

    Args:
        backend_name: Optional backend name to override config. Defaults to DB_CONFIG['BACKEND']

    Returns:
        DatabaseBackend instance

    Raises:
        ValueError: If backend is not recognized
    """
    global _database_backend

    backend_name = backend_name or DB_CONFIG["BACKEND"]

    if (
        _database_backend is None
        or _database_backend.__class__.__name__ != f"{backend_name.capitalize()}Backend"
    ):
        if backend_name not in BACKEND_MAPPING:
            raise ValueError(
                f"Unknown database backend: {backend_name}. "
                f"Supported backends: {', '.join(BACKEND_MAPPING.keys())}"
            )

        backend_class = BACKEND_MAPPING[backend_name]
        config_key = backend_name.upper()
        if config_key == "POSTGRES":
            config_key = "POSTGRESQL"

        _database_backend = backend_class(DB_CONFIG.get(config_key, {}))

    return _database_backend


def switch_backend(backend_name: str) -> DatabaseBackend:
    """Switch to a different database backend at runtime.

    Args:
        backend_name: Name of the backend to switch to

    Returns:
        New DatabaseBackend instance
    """
    global _database_backend
    _database_backend = None
    return get_database_backend(backend_name)
