from django.shortcuts import render, get_object_or_404
from .models import Category, Template
from .wordpress_fetcher import get_category_themes, fetch_wordpress_themes


def home_view(request):
    categories = Category.objects.filter(is_active=True)
    featured_templates = Template.objects.filter(is_active=True, is_featured=True)[:6]
    return render(
        request,
        "catalog/home.html",
        {
            "categories": categories,
            "featured_templates": featured_templates,
        },
    )


def categories_view(request):
    categories = Category.objects.filter(is_active=True)

    # Get all WordPress themes for dynamic count calculation
    all_wp_themes = list(
        Template.objects.filter(is_from_wordpress=True, is_active=True).values(
            "id",
            "name",
            "wordpress_slug",
            "description",
            "screenshot_url",
            "author_name",
            "rating",
            "download_count",
            "wordpress_url",
        )
    )

    # Convert to dict format for matching
    wp_themes_dicts = [
        {
            "id": t["id"],
            "name": t["name"],
            "wordpress_slug": t["wordpress_slug"],
            "description": t["description"],
            "screenshot_url": t["screenshot_url"],
            "author_name": t["author_name"],
            "rating": float(t["rating"]),
            "download_count": t["download_count"],
            "wordpress_url": t["wordpress_url"],
        }
        for t in all_wp_themes
    ]

    # Calculate dynamic theme count for each category
    categories_with_counts = []
    for category in categories:
        # Get matched themes for this category
        matched_themes, _ = get_category_themes(
            wp_themes_dicts, category.slug, matching_count=5, other_count=0
        )

        # Calculate total themes that would be shown (matched + general fallback)
        total_themes = min(10, len(matched_themes))  # Up to 10 themes shown
        if len(matched_themes) < 10:
            # Add general themes to fill up to 10
            matched_slugs = {t["wordpress_slug"] for t in matched_themes}
            available_general = len(
                [t for t in wp_themes_dicts if t["wordpress_slug"] not in matched_slugs]
            )
            additional_needed = 10 - len(matched_themes)
            total_themes += min(additional_needed, available_general)

        # Add internal templates count
        internal_count = category.templates.filter(is_active=True).count()
        total_themes += internal_count

        # Create a category dict with the calculated count
        category_dict = {
            "id": category.id,
            "name": category.name,
            "slug": category.slug,
            "description": category.description,
            "icon": category.icon,
            "image": category.image,
            "is_active": category.is_active,
            "sort_order": category.sort_order,
            "templates_count": total_themes,  # Dynamic count instead of database count
        }
        categories_with_counts.append(category_dict)

    return render(
        request, "catalog/categories.html", {"categories": categories_with_counts}
    )


def category_detail_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)

    # Get WordPress themes for this category
    all_wp_themes = list(
        Template.objects.filter(is_from_wordpress=True, is_active=True).values(
            "id",
            "name",
            "wordpress_slug",
            "description",
            "screenshot_url",
            "author_name",
            "rating",
            "download_count",
            "wordpress_url",
        )
    )

    # Convert to dict format for matching
    wp_themes_dicts = [
        {
            "id": t["id"],
            "name": t["name"],
            "wordpress_slug": t["wordpress_slug"],
            "description": t["description"],
            "screenshot_url": t["screenshot_url"],
            "author_name": t["author_name"],
            "rating": float(t["rating"]),
            "download_count": t["download_count"],
            "wordpress_url": t["wordpress_url"],
        }
        for t in all_wp_themes
    ]

    wp_theme_list = []
    matched_theme_list = []
    general_theme_list = []

    if wp_themes_dicts:
        # Get matching themes for this category
        matched_themes, _ = get_category_themes(
            wp_themes_dicts, category.slug, matching_count=5, other_count=0
        )

        # If we have fewer than 10 themes, fill with general commerce themes
        total_needed = 10
        current_count = len(matched_themes)

        if current_count < total_needed:
            # Get all themes that weren't matched to this category
            matched_slugs = {t["wordpress_slug"] for t in matched_themes}
            general_themes = [
                t for t in wp_themes_dicts if t["wordpress_slug"] not in matched_slugs
            ]

            # Shuffle and take what we need
            import random

            random.shuffle(general_themes)
            additional_needed = total_needed - current_count
            general_themes = general_themes[:additional_needed]

            # Combine matched and general themes
            all_selected_themes = matched_themes + general_themes
        else:
            # We have enough matched themes
            all_selected_themes = matched_themes[:total_needed]
            general_themes = []

        # Add actual Template object IDs and categorize
        for t in matched_themes:
            try:
                template_obj = Template.objects.get(wordpress_slug=t["wordpress_slug"])
                t["id"] = template_obj.id
                t["is_matched"] = True
                matched_theme_list.append(t)
            except Template.DoesNotExist:
                pass

        for t in general_themes:
            try:
                template_obj = Template.objects.get(wordpress_slug=t["wordpress_slug"])
                t["id"] = template_obj.id
                t["is_matched"] = False
                general_theme_list.append(t)
            except Template.DoesNotExist:
                pass

        wp_theme_list = matched_theme_list + general_theme_list

    # Get internal templates
    internal_templates = list(category.templates.filter(is_active=True))

    return render(
        request,
        "catalog/category_detail.html",
        {
            "category": category,
            "wp_themes": wp_theme_list,
            "internal_templates": internal_templates,
            "total_templates": len(wp_theme_list) + len(internal_templates),
        },
    )


def template_detail_view(request, slug):
    template = get_object_or_404(Template, slug=slug, is_active=True)
    return render(request, "catalog/template_detail.html", {"template": template})
