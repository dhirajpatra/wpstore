"""
Fetches WordPress eCommerce themes and maps them to categories.
Uses WordPress.org REST API for reliable theme data.
"""
import requests
from django.utils.text import slugify
import logging

logger = logging.getLogger(__name__)

# Category keyword mapping for matching WordPress themes
CATEGORY_KEYWORDS = {
    'fashion': ['fashion', 'clothing', 'apparel', 'boutique', 'dress', 'garment', 'wardrobe', 'style', 'shop', 'shoe', 'shirt', 'watch', 'wear'],
    'electronics': ['electronics', 'tech', 'gadget', 'device', 'computer', 'mobile', 'hardware', 'digital', 'electronic', 'phone', 'laptop', 'camera'],
    'food': ['food', 'restaurant', 'cafe', 'bakery', 'dessert', 'coffee', 'pizzeria', 'diner', 'bistro', 'food shop', 'grocery', 'organic', 'vegetable', 'fruit'],
    'beauty': ['beauty', 'salon', 'makeup', 'cosmetic', 'spa', 'hair', 'wellness', 'fragrance', 'perfume', 'skincare', 'yoga'],
    'home': ['home', 'furniture', 'interior', 'decor', 'architecture', 'kitchen', 'cleaning', 'garden', 'living', 'bedroom', 'real estate', 'architect'],
    'jewellery': ['jewellery', 'jewelry', 'ornament', 'diamond', 'gold', 'accessories', 'gemstone', 'bracelet', 'necklace', 'earring'],
    'sports': ['sports', 'fitness', 'gym', 'workout', 'yoga', 'athlete', 'cycling', 'soccer', 'football', 'basketball', 'training'],
    'books': ['book', 'stationery', 'publishing', 'library', 'education', 'learning', 'school', 'university', 'bookstore', 'author'],
}


def fetch_wordpress_themes(search_query='commerce', pages=5, browse=None, limit=None):
    """
    Fetches WordPress themes from WordPress.org API.
    
    Args:
        search_query (str): Search term (default: 'commerce')
        pages (int): Number of pages to fetch (50 themes per page)
        browse (str): Browse type (popular, new, updated)
        limit (int): Total number of themes to fetch (None for no limit)
    
    Returns:
        list: List of theme dictionaries with metadata
    """
    themes = []
    api_url = 'https://api.wordpress.org/themes/info/1.1/'
    
    # If limit is provided, adjust pages to fetch enough data
    if limit:
        pages = (limit // 50) + (1 if limit % 50 > 0 else 0)
    
    for page in range(1, pages + 1):
        try:
            # Using v1.1 format with direct URL parameters for reliable pagination
            params = {
                'action': 'query_themes',
                'request[page]': str(page),
                'request[per_page]': '50',
                'request[fields][description]': '1',
                'request[fields][rating]': '1',
                'request[fields][downloaded]': '1',
                'request[fields][screenshot_url]': '1',
                'request[fields][author]': '1',
            }
            if browse:
                params['request[browse]'] = browse
            else:
                params['request[search]'] = search_query
            
            response = requests.get(api_url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            page_themes = data.get('themes', [])
            
            if not page_themes:
                break
            
            for theme_data in page_themes:
                try:
                    theme = parse_api_theme(theme_data)
                    if theme:
                        themes.append(theme)
                        
                        # Stop if limit reached
                        if limit and len(themes) >= limit:
                            logger.info(f"Reached limit of {limit} themes.")
                            return themes
                except:
                    continue
            
            logger.info(f"Fetched {len(page_themes)} themes from page {page}")
                    
        except Exception as e:
            logger.error(f"Error fetching page {page}: {e}")
            continue
    
    logger.info(f"Successfully fetched {len(themes)} total themes")
    return themes


def parse_api_theme(theme_data):
    """Parse a theme from WordPress.org API response."""
    try:
        # Safely parse rating
        rating_value = theme_data.get('rating', 0)
        try:
            rating = float(rating_value) if rating_value else 0.0
        except (ValueError, TypeError):
            rating = 0.0
        
        # Safely parse download count
        download_count = theme_data.get('downloaded', 0)
        if not download_count or download_count is None:
            download_count = 0
        
        # Author can be a dict (v1.2) or string (v1.1)
        author = theme_data.get('author', '')
        if isinstance(author, dict):
            author_name = author.get('display_name', author.get('author', ''))
        else:
            author_name = str(author)
        
        # Screenshot URL
        screenshot = theme_data.get('screenshot_url', '')
        if screenshot and not screenshot.startswith('http'):
            screenshot = 'https:' + screenshot
        
        return {
            'name': theme_data.get('name', ''),
            'wordpress_slug': theme_data.get('slug', ''),
            'description': theme_data.get('description', ''),
            'screenshot_url': screenshot,
            'author_name': author_name,
            'rating': rating,
            'download_count': download_count,
            'wordpress_url': f"https://wordpress.org/themes/{theme_data.get('slug', '')}/",
        }
    except Exception as e:
        logger.error(f"Error parsing theme data: {e}")
        return None


def match_themes_to_category(themes, category_slug):
    """
    Matches fetched themes to a category based on keywords.
    Returns matching themes scored by relevance.
    
    Args:
        themes (list): List of theme dictionaries
        category_slug (str): Category slug to match
    
    Returns:
        list: Sorted list of matched themes with scores
    """
    keywords = CATEGORY_KEYWORDS.get(category_slug, [])
    if not keywords:
        return []
    
    matched_themes = []
    
    for theme in themes:
        score = calculate_match_score(
            theme['name'],
            theme['description'],
            keywords
        )
        
        if score > 0:
            theme['match_score'] = score
            matched_themes.append(theme)
    
    # Sort by score descending
    matched_themes.sort(key=lambda x: x['match_score'], reverse=True)
    
    return matched_themes


def calculate_match_score(name, description, keywords):
    """
    Calculate relevance score for theme based on keywords in name and description.
    """
    text = f"{name} {description}".lower()
    score = 0
    
    for keyword in keywords:
        # Name match worth more points
        if keyword in name.lower():
            score += 10
        
        # Description match
        if keyword in text:
            score += 5
    
    return score


def get_category_themes(themes, category_slug, matching_count=5, other_count=5):
    """
    Get top matching themes + random other themes for a category.
    
    Args:
        themes (list): All fetched themes
        category_slug (str): Category slug
        matching_count (int): Number of matching themes to return
        other_count (int): Number of random other themes to return
    
    Returns:
        tuple: (matched_themes, other_themes)
    """
    matched = match_themes_to_category(themes, category_slug)
    
    # Get top N matched themes
    top_matched = matched[:matching_count]
    
    # Get non-matched themes for variety
    matched_slugs = {t['wordpress_slug'] for t in top_matched}
    non_matched = [t for t in themes if t['wordpress_slug'] not in matched_slugs]
    
    # Shuffle and get top N
    import random
    random.shuffle(non_matched)
    other_themes = non_matched[:other_count]
    
    return top_matched, other_themes
