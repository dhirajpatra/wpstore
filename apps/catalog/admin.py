from django.contrib import admin
from .models import Category, Template


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "sort_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "is_active",
        "is_featured",
        "sort_order",
        "thumbnail",
    )
    list_filter = ("category", "is_active", "is_featured")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at",)
    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "name",
                    "slug",
                    "category",
                    "description",
                    "is_active",
                    "is_featured",
                    "sort_order",
                )
            },
        ),
        (
            "Images",
            {
                "fields": ("thumbnail", "image_1", "image_2", "image_3", "image_4"),
                "classes": ("collapse",),
            },
        ),
        (
            "Template Details",
            {
                "fields": ("preview_url", "template_path", "features"),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at",),
                "classes": ("collapse",),
            },
        ),
    )
