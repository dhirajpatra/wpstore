"""Base repository class for database operations.

All database operations should inherit from this to maintain abstraction.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from datetime import datetime


class BaseRepository(ABC):
    """Abstract base class for all data repositories.

    Repositories implement the data access logic and abstract away the underlying
    database implementation. By inheriting from this class, you ensure that the
    application code remains independent of the database backend.
    """

    def __init__(self, collection_name: str):
        """Initialize the repository.

        Args:
            collection_name: Name of the collection/table in the database
        """
        self.collection_name = collection_name

    @abstractmethod
    def create(self, **kwargs) -> str:
        """Create a new document.

        Returns:
            Document ID/primary key
        """
        pass

    @abstractmethod
    def read(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Read a single document by ID.

        Returns:
            Document data or None if not found
        """
        pass

    @abstractmethod
    def update(self, doc_id: str, **kwargs) -> bool:
        """Update a document.

        Returns:
            True if successful, False otherwise
        """
        pass

    @abstractmethod
    def delete(self, doc_id: str) -> bool:
        """Delete a document.

        Returns:
            True if successful, False otherwise
        """
        pass

    @abstractmethod
    def list(
        self,
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """List documents with optional filtering.

        Args:
            filters: Dictionary of field:value filters
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of documents
        """
        pass

    @abstractmethod
    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count documents matching filters.

        Returns:
            Number of matching documents
        """
        pass

    @abstractmethod
    def exists(self, doc_id: str) -> bool:
        """Check if a document exists.

        Returns:
            True if document exists, False otherwise
        """
        pass

    @abstractmethod
    def batch_create(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Batch create documents.

        Returns:
            List of created document IDs
        """
        pass

    @abstractmethod
    def batch_update(self, documents: List[Dict[str, Any]]) -> bool:
        """Batch update documents.

        Returns:
            True if all updates successful
        """
        pass

    @abstractmethod
    def batch_delete(self, doc_ids: List[str]) -> bool:
        """Batch delete documents.

        Returns:
            True if all deletes successful
        """
        pass


def get_db_client():
    """Get the appropriate database client based on configuration.

    Returns:
        Database client instance (Firestore, PostgreSQL, etc.)
    """
    from .config import get_database_backend

    backend = get_database_backend()
    return backend.get_client()
