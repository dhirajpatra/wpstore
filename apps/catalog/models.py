from django.db import models


class Category(models.Model):
    """Niche categories e.g. Fashion, Electronics, Food"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=100, blank=True, help_text="FontAwesome icon class e.g. fa-shirt")
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Template(models.Model):
    """WooCommerce / WordPress site templates."""
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='templates')
    description = models.TextField(blank=True)
    thumbnail = models.ImageField(upload_to='templates/thumbnails/', blank=True, null=True)
    preview_url = models.URLField(blank=True, help_text="Live demo URL of the template")
    # Internal path on server where template files are stored
    template_path = models.CharField(
        max_length=500, blank=True,
        help_text="Folder path on Hostinger where this template's files exist"
    )
    features = models.JSONField(default=list, help_text="Key features list e.g. ['WooCommerce', 'Payment Gateway']")
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sort_order', 'name']

    def __str__(self):
        return f"{self.name} ({self.category.name})"
