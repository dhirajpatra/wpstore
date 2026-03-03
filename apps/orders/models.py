from django.db import models
from django.conf import settings


class Order(models.Model):
    """
    Core order — created when user selects template + domain and confirms.
    Admin fulfills manually on Hostinger then marks as completed.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),          # Just placed
        ('in_progress', 'In Progress'),  # Admin started work
        ('completed', 'Completed'),      # Site is live
        ('failed', 'Failed'),            # Something went wrong
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders'
    )
    subscription = models.ForeignKey(
        'subscriptions.Subscription', on_delete=models.SET_NULL, null=True, blank=True
    )
    template = models.ForeignKey(
        'catalog.Template', on_delete=models.PROTECT
    )

    # Domain info
    domain_name = models.CharField(max_length=255, help_text="e.g. mycoolshop.com")
    domain_registrar = models.CharField(
        max_length=100, blank=True,
        help_text="Where the domain is registered e.g. GoDaddy, Namecheap"
    )
    domain_notes = models.TextField(
        blank=True,
        help_text="Any additional domain/DNS instructions from the client"
    )

    # Site configuration preferences
    site_title = models.CharField(max_length=200, blank=True)
    admin_email = models.EmailField(help_text="WP admin email for the new site")
    notes_from_client = models.TextField(blank=True, help_text="Any customization requests")

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    status_notes = models.TextField(blank=True, help_text="Admin notes on status")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.pk} — {self.domain_name} ({self.status})"

    def get_status_badge_class(self):
        classes = {
            'pending': 'warning',
            'in_progress': 'info',
            'completed': 'success',
            'failed': 'danger',
            'cancelled': 'secondary',
        }
        return classes.get(self.status, 'secondary')


class OrderDelivery(models.Model):
    """
    Stores the delivery details filled by admin after site setup.
    Sent to client via welcome email.
    """
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery')

    # Hostinger / Site details
    site_url = models.URLField(help_text="Live site URL e.g. https://mycoolshop.com")
    wp_admin_url = models.URLField(blank=True, default='')
    wp_admin_username = models.CharField(max_length=100)
    wp_admin_password = models.CharField(max_length=200)

    # Hosting account details
    hostinger_username = models.CharField(max_length=100, blank=True)
    hostinger_password = models.CharField(max_length=200, blank=True)
    hostinger_panel_url = models.URLField(blank=True)

    # Email account details
    email_address = models.EmailField(blank=True, help_text="e.g. info@mycoolshop.com")
    email_password = models.CharField(max_length=200, blank=True)
    smtp_host = models.CharField(max_length=200, blank=True)
    smtp_port = models.CharField(max_length=10, blank=True, default='587')

    # FTP / File manager
    ftp_host = models.CharField(max_length=200, blank=True)
    ftp_username = models.CharField(max_length=100, blank=True)
    ftp_password = models.CharField(max_length=200, blank=True)

    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Delivery for Order #{self.order.pk}"
