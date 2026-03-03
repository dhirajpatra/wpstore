from django.db import models
from django.utils import timezone
from apps.accounts.models import User


class Plan(models.Model):
    BILLING_CHOICES = [('monthly', 'Monthly'), ('yearly', 'Yearly'), ('lifetime', 'Lifetime')]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CHOICES, default='monthly')
    features = models.JSONField(default=list, help_text='List of feature strings')
    max_sites = models.PositiveIntegerField(default=1, help_text='Max sites this plan allows')
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'price']

    def __str__(self):
        return f"{self.name} — ₹{self.price}/{self.billing_cycle}"


class Subscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('pending_payment', 'Pending Payment'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_payment')
    payment_id = models.CharField(max_length=300, blank=True, help_text='Razorpay/Stripe Payment ID')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.plan.name} ({self.status})"

    @property
    def is_active(self):
        if self.status != 'active':
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True

    @property
    def is_valid(self):
        """Alias for is_active for compatibility."""
        return self.is_active
