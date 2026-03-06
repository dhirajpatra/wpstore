from django.core.management.base import BaseCommand
from apps.catalog.models import Category, Template
from apps.catalog.wordpress_fetcher import (
    fetch_wordpress_themes,
    match_themes_to_category,
)
from django.utils.text import slugify
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Fetches WordPress eCommerce themes and populates the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing WordPress themes before fetching",
        )
        parser.add_argument(
            "--pages",
            type=int,
            default=5,
            help="Number of WordPress pages to fetch (default: 5)",
        )

    def handle(self, *args, **options):
        clear_existing = options["clear"]
        pages = options["pages"]

        self.stdout.write(self.style.SUCCESS("🚀 Starting WordPress theme fetch..."))

        # Clear existing WordPress themes if requested
        if clear_existing:
            count = Template.objects.filter(is_from_wordpress=True).delete()[0]
            self.stdout.write(
                self.style.WARNING(f"❌ Deleted {count} existing WordPress themes")
            )

        # Fetch themes from WordPress.org
        self.stdout.write("📥 Fetching themes from WordPress.org...")
        try:
            themes = fetch_wordpress_themes(search_query="commerce", pages=pages)
            self.stdout.write(self.style.SUCCESS(f"✅ Fetched {len(themes)} themes"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error fetching themes: {e}"))
            return

        if not themes:
            self.stdout.write(self.style.ERROR("❌ No themes fetched"))
            return

        # Get or create categories
        categories = Category.objects.filter(is_active=True)

        if not categories.exists():
            self.stdout.write(
                self.style.WARNING(
                    "⚠️  No categories found. Creating standard categories..."
                )
            )
            categories_data = [
                {"name": "Fashion", "slug": "fashion", "icon": "fa-shirt"},
                {"name": "Electronics", "slug": "electronics", "icon": "fa-laptop"},
                {"name": "Food", "slug": "food", "icon": "fa-utensils"},
            ]
            for cat_data in categories_data:
                Category.objects.create(**cat_data)
            categories = Category.objects.filter(is_active=True)

        # Process themes for each category
        total_created = 0
        total_updated = 0

        for category in categories:
            self.stdout.write(f"\n📂 Processing category: {category.name}")

            # Match themes to category
            matched_themes = match_themes_to_category(themes, category.slug)

            if not matched_themes:
                self.stdout.write(
                    self.style.WARNING(f"  ⚠️  No matching themes for {category.name}")
                )
                continue

            # Take top 10 matched themes (5 best + 5 random from rest)
            selected_themes = matched_themes[:10]

            for theme_data in selected_themes:
                try:
                    # Create unique slug combining name and wordpress slug
                    theme_slug = (
                        f"{slugify(theme_data['name'])}-{theme_data['wordpress_slug']}"[
                            :100
                        ]
                    )

                    # Safely extract and validate numeric fields
                    try:
                        rating = float(theme_data.get("rating", 0)) or 0
                        # Ensure rating is within valid range for DecimalField(max_digits=3, decimal_places=2)
                        rating = min(max(rating, 0), 9.99)
                    except (ValueError, TypeError):
                        rating = 0

                    try:
                        download_count = int(theme_data.get("download_count", 0)) or 0
                    except (ValueError, TypeError):
                        download_count = 0

                    # Get or create template
                    template, created = Template.objects.get_or_create(
                        wordpress_slug=theme_data["wordpress_slug"],
                        defaults={
                            "name": theme_data["name"],
                            "slug": theme_slug,
                            "category": category,
                            "description": theme_data["description"],
                            "screenshot_url": theme_data["screenshot_url"],
                            "author_name": theme_data["author_name"],
                            "rating": rating,
                            "download_count": download_count,
                            "wordpress_url": theme_data["wordpress_url"],
                            "is_from_wordpress": True,
                            "is_active": True,
                        },
                    )

                    if created:
                        total_created += 1
                        self.stdout.write(f'  ✅ Created: {theme_data["name"]}')
                    else:
                        # Update existing
                        template.rating = float(theme_data.get("rating", 0))
                        template.download_count = int(
                            theme_data.get("download_count", 0)
                        )
                        template.save()
                        total_updated += 1
                        self.stdout.write(f'  🔄 Updated: {theme_data["name"]}')

                except Exception as e:
                    import traceback

                    self.stdout.write(
                        self.style.ERROR(
                            f'  ❌ Error processing {theme_data["name"]}: {type(e).__name__}: {str(e)}'
                        )
                    )
                    # Skip this theme but continue processing others
                    logger.exception(f"Failed to process theme {theme_data['name']}")

        self.stdout.write(self.style.SUCCESS(f"\n✅ Complete!"))
        self.stdout.write(f"   Created: {total_created}")
        self.stdout.write(f"   Updated: {total_updated}")
