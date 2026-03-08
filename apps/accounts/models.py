from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model.
    Extending AbstractUser so we can add fields without breaking Django auth.
    This can be extracted to a separate auth microservice later.
    """
    phone = models.CharField(max_length=20, blank=True)
    company_name = models.CharField(max_length=200, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='India')
    pincode = models.CharField(max_length=20, blank=True)
    is_email_verified = models.BooleanField(default=False)
    
    # AI Chat Token Tracking
    daily_token_usage = models.IntegerField(default=0)
    last_token_reset = models.DateTimeField(auto_now_add=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'accounts_user'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.email})"

    @property
    def active_subscription(self):
        """Returns the user's current active subscription or None."""
        return self.subscriptions.filter(status='active').first()
