from django.core.management.base import BaseCommand
from apps.catalog.models import Category, Template
from apps.catalog.wordpress_fetcher import (
    fetch_wordpress_themes,
    match_themes_to_category,
    CATEGORY_KEYWORDS,
    calculate_match_score,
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
        parser.add_argument(
            "--query",
            type=str,
            default="commerce",
            help="Search query for WordPress themes (default: 'commerce')",
        )
        parser.add_argument(
            "--browse",
            type=str,
            choices=["popular", "new", "updated"],
            help="Browse WordPress themes by category (popular, new, updated)",
        )
        parser.add_argument(
            "--limit",
            type=int,
            help="Total number of themes to fetch (defaults to categories * 10)",
        )

    def handle(self, *args, **options):
        clear_existing = options["clear"]
        pages = options["pages"]
        search_query = options["query"]
        browse = options["browse"]
        limit = options["limit"]

        # Get or create categories
        categories = Category.objects.filter(is_active=True)
        if not categories.exists():
            # Create standard categories if none exist (same logic as before)
            categories_data = [
                {"name": "Fashion", "slug": "fashion", "icon": "fas fa-shirt"},
                {"name": "Electronics", "slug": "electronics", "icon": "fas fa-laptop"},
                {"name": "Food", "slug": "food", "icon": "fas fa-utensils"},
            ]
            for cat_data in categories_data:
                Category.objects.create(**cat_data)
            categories = Category.objects.filter(is_active=True)

        # Calculate limit if not provided
        if limit is None:
            limit = categories.count() * 10
            self.stdout.write(f"ℹ️  No limit specified. Calculated limit: {limit} (Categories count: {categories.count()} * 10)")

        if browse:
            self.stdout.write(self.style.SUCCESS(f"🚀 Starting WordPress theme fetch for browse: {browse} (Limit: {limit})..."))
        else:
            self.stdout.write(self.style.SUCCESS(f"🚀 Starting WordPress theme fetch for query: {search_query} (Limit: {limit})..."))

        # Clear existing WordPress themes if requested
        if clear_existing:
            count = Template.objects.filter(is_from_wordpress=True).delete()[0]
            self.stdout.write(
                self.style.WARNING(f"❌ Deleted {count} existing WordPress themes")
            )

        # Fetch themes from WordPress.org
        if browse:
            self.stdout.write(f"📥 Fetching {browse} themes from WordPress.org...")
        else:
            self.stdout.write(f"📥 Fetching themes from WordPress.org for: {search_query}...")
            
        try:
            themes = fetch_wordpress_themes(search_query=search_query, pages=pages, browse=browse, limit=limit)
            self.stdout.write(self.style.SUCCESS(f"✅ Fetched {len(themes)} themes"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error fetching themes: {e}"))
            return

        if not themes:
            self.stdout.write(self.style.ERROR("❌ No themes fetched"))
            return

        # We already fetched categories above

        # Process themes
        total_created = 0
        total_updated = 0
        
        # Get general category as fallback
        general_category, _ = Category.objects.get_or_create(
            slug='general', 
            defaults={'name': 'General & Others', 'icon': 'fa-solid fa-cart-arrow-down', 'is_active': True}
        )

        for theme_data in themes:
            try:
                # Find best matching category
                best_category = None
                highest_score = 0
                
                for category in categories:
                    if category.slug == 'general':
                        continue
                        
                    keywords = CATEGORY_KEYWORDS.get(category.slug, [])
                    score = calculate_match_score(
                        theme_data['name'], 
                        theme_data['description'], 
                        keywords
                    )
                    
                    if score > highest_score:
                        highest_score = score
                        best_category = category
                
                # Fallback to general if no match
                if not best_category:
                    best_category = general_category

                # Create unique slug
                theme_slug = f"{slugify(theme_data['name'])}-{theme_data['wordpress_slug']}"[:100]

                # Parse rating/downloads
                try:
                    rating = float(theme_data.get("rating", 0)) or 0
                    rating = min(max(rating, 0), 9.99)
                except:
                    rating = 0
                try:
                    download_count = int(theme_data.get("download_count", 0)) or 0
                except:
                    download_count = 0

                # Get or create template
                template, created = Template.objects.get_or_create(
                    wordpress_slug=theme_data["wordpress_slug"],
                    defaults={
                        "name": theme_data["name"],
                        "slug": theme_slug,
                        "category": best_category,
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
                else:
                    # Update existing
                    template.rating = rating
                    template.download_count = download_count
                    template.save()
                    total_updated += 1

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  ❌ Error processing {theme_data['name']}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"\n✅ Complete!"))
        self.stdout.write(f"   Created: {total_created}")
        self.stdout.write(f"   Updated: {total_updated}")
