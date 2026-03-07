"""Example repository implementations for WPStore models.

This file demonstrates how to create repositories for each model.
Start using these instead of direct Django model queries.
"""

from core.db.firestore_repo import FirestoreRepository


class UserRepository(FirestoreRepository):
    """Repository for User model operations."""

    def __init__(self):
        super().__init__("users")

    def get_by_email(self, email: str):
        """Get user by email address."""
        results = self.list(filters={"email": email})
        return results[0] if results else None

    def get_by_username(self, username: str):
        """Get user by username."""
        results = self.list(filters={"username": username})
        return results[0] if results else None


class SubscriptionRepository(FirestoreRepository):
    """Repository for Subscription model operations."""

    def __init__(self):
        super().__init__("subscriptions")

    def get_active_for_user(self, user_id: str):
        """Get active subscription for a user."""
        results = self.list(filters={"user_id": user_id, "status": "active"})
        return results[0] if results else None

    def get_user_subscriptions(self, user_id: str, limit: int = 10):
        """Get all subscriptions for a user."""
        return self.list(filters={"user_id": user_id}, limit=limit)


class PlanRepository(FirestoreRepository):
    """Repository for Plan model operations."""

    def __init__(self):
        super().__init__("plans")

    def get_active_plans(self):
        """Get all active plans."""
        return self.list(filters={"is_active": True})

    def get_by_slug(self, slug: str):
        """Get plan by slug."""
        results = self.list(filters={"slug": slug})
        return results[0] if results else None


class OrderRepository(FirestoreRepository):
    """Repository for Order model operations."""

    def __init__(self):
        super().__init__("orders")

    def get_user_orders(self, user_id: str):
        """Get all orders for a user."""
        return self.list(filters={"user_id": user_id})

    def get_pending_orders(self):
        """Get all pending orders."""
        return self.list(filters={"status": "pending"})


class TemplateRepository(FirestoreRepository):
    """Repository for Template model operations."""

    def __init__(self):
        super().__init__("templates")

    def get_active_templates(self):
        """Get all active templates."""
        return self.list(filters={"is_active": True})

    def get_by_category(self, category_id: str):
        """Get templates by category."""
        return self.list(filters={"category_id": category_id})


class CategoryRepository(FirestoreRepository):
    """Repository for Category model operations."""

    def __init__(self):
        super().__init__("categories")

    def get_active_categories(self):
        """Get all active categories."""
        return self.list(filters={"is_active": True})


class NotificationRepository(FirestoreRepository):
    """Repository for Notification model operations."""

    def __init__(self):
        super().__init__("notifications")

    def get_unread_for_user(self, user_id: str):
        """Get unread notifications for a user."""
        return self.list(filters={"user_id": user_id, "is_read": False})

    def get_user_notifications(self, user_id: str, limit: int = 20):
        """Get recent notifications for a user."""
        return self.list(filters={"user_id": user_id}, limit=limit)


# Global repository instances (singleton pattern)
_repos = {}


def get_user_repo() -> UserRepository:
    """Get or create UserRepository instance."""
    if "user" not in _repos:
        _repos["user"] = UserRepository()
    return _repos["user"]


def get_subscription_repo() -> SubscriptionRepository:
    """Get or create SubscriptionRepository instance."""
    if "subscription" not in _repos:
        _repos["subscription"] = SubscriptionRepository()
    return _repos["subscription"]


def get_plan_repo() -> PlanRepository:
    """Get or create PlanRepository instance."""
    if "plan" not in _repos:
        _repos["plan"] = PlanRepository()
    return _repos["plan"]


def get_order_repo() -> OrderRepository:
    """Get or create OrderRepository instance."""
    if "order" not in _repos:
        _repos["order"] = OrderRepository()
    return _repos["order"]


def get_template_repo() -> TemplateRepository:
    """Get or create TemplateRepository instance."""
    if "template" not in _repos:
        _repos["template"] = TemplateRepository()
    return _repos["template"]


def get_category_repo() -> CategoryRepository:
    """Get or create CategoryRepository instance."""
    if "category" not in _repos:
        _repos["category"] = CategoryRepository()
    return _repos["category"]


def get_notification_repo() -> NotificationRepository:
    """Get or create NotificationRepository instance."""
    if "notification" not in _repos:
        _repos["notification"] = NotificationRepository()
    return _repos["notification"]
