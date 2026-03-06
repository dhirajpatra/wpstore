from django.db import models
from django.utils.text import slugify
import os


def template_image_upload_path(instance, filename):
    """Upload path for template images: templates/category_slug/template_slug/filename"""
    category_slug = (
        slugify(instance.category.name) if instance.category else "uncategorized"
    )
    template_slug = slugify(instance.name)
    return f"templates/{category_slug}/{template_slug}/{filename}"


class Category(models.Model):
    """Niche categories e.g. Fashion, Electronics, Food"""

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=100, blank=True, help_text="FontAwesome icon class e.g. fa-shirt"
    )
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Template(models.Model):
    """WooCommerce / WordPress site templates."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="templates"
    )
    description = models.TextField(blank=True)
    thumbnail = models.ImageField(
        upload_to=template_image_upload_path, blank=True, null=True
    )
    # Additional template images
    image_1 = models.ImageField(
        upload_to=template_image_upload_path,
        blank=True,
        null=True,
        help_text="Additional template image 1",
    )
    image_2 = models.ImageField(
        upload_to=template_image_upload_path,
        blank=True,
        null=True,
        help_text="Additional template image 2",
    )
    image_3 = models.ImageField(
        upload_to=template_image_upload_path,
        blank=True,
        null=True,
        help_text="Additional template image 3",
    )
    image_4 = models.ImageField(
        upload_to=template_image_upload_path,
        blank=True,
        null=True,
        help_text="Additional template image 4",
    )
    preview_url = models.URLField(blank=True, help_text="Live demo URL of the template")
    # Internal path on server where template files are stored
    template_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Folder path on Hostinger where this template's files exist",
    )
    features = models.JSONField(
        default=list,
        help_text="Key features list e.g. ['WooCommerce', 'Payment Gateway']",
    )

    # WordPress integration fields
    is_from_wordpress = models.BooleanField(
        default=False, help_text="Fetched from WordPress.org"
    )
    wordpress_slug = models.CharField(
        max_length=200, blank=True, help_text="Theme slug on WordPress.org"
    )
    screenshot_url = models.URLField(
        blank=True, help_text="Theme screenshot URL from WordPress.org"
    )
    author_name = models.CharField(
        max_length=200, blank=True, help_text="Theme author name"
    )
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=0, help_text="Rating from WordPress.org"
    )
    download_count = models.IntegerField(
        default=0, help_text="Times downloaded from WordPress.org"
    )
    wordpress_url = models.URLField(
        blank=True, help_text="Link to WordPress.org theme page"
    )

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.name} ({self.category.name})"
