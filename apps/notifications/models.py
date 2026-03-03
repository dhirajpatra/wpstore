from django.db import models
from django.conf import settings


class Notification(models.Model):
    """In-app notifications shown in user dashboard."""
    TYPE_CHOICES = [
        ('order_placed', 'Order Placed'),
        ('order_in_progress', 'Order In Progress'),
        ('order_completed', 'Order Completed'),
        ('order_failed', 'Order Failed'),
        ('subscription_activated', 'Subscription Activated'),
        ('subscription_expiring', 'Subscription Expiring Soon'),
        ('general', 'General'),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default='general')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.title}"
