"""Firestore-specific repository implementation.

This module provides the Firestore implementation of the BaseRepository.
Switch to another backend by implementing a different repository class.
"""

from typing import Any, Dict, List, Optional, Union
from datetime import datetime
from .base import BaseRepository
from .config import get_database_backend


class FirestoreRepository(BaseRepository):
    """Firestore implementation of the data repository.

    All database operations are performed through Firestore.
    This is currently the primary backend but can be replaced with other implementations.
    """

    def __init__(self, collection_name: str):
        super().__init__(collection_name)
        self.db = get_database_backend().get_client()
        self.collection = self.db.collection(collection_name)

    def create(self, **kwargs) -> str:
        """Create a new Firestore document."""
        # Add timestamps if not provided
        if "created_at" not in kwargs:
            kwargs["created_at"] = datetime.utcnow()
        if "updated_at" not in kwargs:
            kwargs["updated_at"] = datetime.utcnow()

        _, doc_ref = self.collection.add(kwargs)
        return doc_ref.id

    def read(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Read a single Firestore document."""
        doc = self.collection.document(doc_id).get()
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id  # Include the document ID
            return data
        return None

    def update(self, doc_id: str, **kwargs) -> bool:
        """Update a Firestore document."""
        # Add update timestamp
        kwargs["updated_at"] = datetime.utcnow()

        try:
            self.collection.document(doc_id).update(kwargs)
            return True
        except Exception as e:
            print(f"Error updating document {doc_id}: {str(e)}")
            return False

    def delete(self, doc_id: str) -> bool:
        """Delete a Firestore document."""
        try:
            self.collection.document(doc_id).delete()
            return True
        except Exception as e:
            print(f"Error deleting document {doc_id}: {str(e)}")
            return False

    def list(
        self,
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """List Firestore documents with filtering."""
        query = self.collection

        # Apply filters
        if filters:
            for field, value in filters.items():
                # Support different filter operators: >, <, >=, <=, !=, array-contains
                if isinstance(value, dict):
                    # Support dict-based operators like {'>=': 100}
                    for op, val in value.items():
                        if op == ">":
                            query = query.where(field, ">", val)
                        elif op == "<":
                            query = query.where(field, "<", val)
                        elif op == ">=":
                            query = query.where(field, ">=", val)
                        elif op == "<=":
                            query = query.where(field, "<=", val)
                        elif op == "!=":
                            query = query.where(field, "!=", val)
                        elif op == "array-contains":
                            query = query.where(field, "array-contains", val)
                else:
                    # Simple equality filter
                    query = query.where(field, "==", value)

        # Apply pagination
        if offset > 0:
            query = query.offset(offset)
        if limit:
            query = query.limit(limit)

        # Execute query and format results
        docs = query.stream()
        results = []
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            results.append(data)
        return results

    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count documents matching filters."""
        query = self.collection

        if filters:
            for field, value in filters.items():
                if isinstance(value, dict):
                    for op, val in value.items():
                        if op == ">":
                            query = query.where(field, ">", val)
                        elif op == "<":
                            query = query.where(field, "<", val)
                        elif op == ">=":
                            query = query.where(field, ">=", val)
                        elif op == "<=":
                            query = query.where(field, "<=", val)
                        elif op == "!=":
                            query = query.where(field, "!=", val)
                else:
                    query = query.where(field, "==", value)

        return len(list(query.stream()))

    def exists(self, doc_id: str) -> bool:
        """Check if a Firestore document exists."""
        return self.collection.document(doc_id).get().exists

    def batch_create(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Batch create Firestore documents."""
        batch = self.db.batch()
        doc_ids = []

        for doc_data in documents:
            if "created_at" not in doc_data:
                doc_data["created_at"] = datetime.utcnow()
            if "updated_at" not in doc_data:
                doc_data["updated_at"] = datetime.utcnow()

            doc_ref = self.collection.document()
            batch.set(doc_ref, doc_data)
            doc_ids.append(doc_ref.id)

        batch.commit()
        return doc_ids

    def batch_update(self, documents: List[Dict[str, Any]]) -> bool:
        """Batch update Firestore documents.

        Args:
            documents: List of dicts with 'id' key and fields to update
        """
        try:
            batch = self.db.batch()

            for doc_data in documents:
                doc_id = doc_data.pop("id", None)
                if not doc_id:
                    continue

                doc_data["updated_at"] = datetime.utcnow()
                batch.update(self.collection.document(doc_id), doc_data)

            batch.commit()
            return True
        except Exception as e:
            print(f"Error batch updating documents: {str(e)}")
            return False

    def batch_delete(self, doc_ids: List[str]) -> bool:
        """Batch delete Firestore documents."""
        try:
            batch = self.db.batch()

            for doc_id in doc_ids:
                batch.delete(self.collection.document(doc_id))

            batch.commit()
            return True
        except Exception as e:
            print(f"Error batch deleting documents: {str(e)}")
            return False
