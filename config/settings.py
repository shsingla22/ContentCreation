"""
Configuration settings for the News Curation Engine.
All sensitive keys are loaded from environment variables.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --- API Keys (loaded from .env) ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_SECRET = os.getenv("TWITTER_ACCESS_SECRET", "")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")
INSTAGRAM_USERNAME = os.getenv("INSTAGRAM_USERNAME", "")
INSTAGRAM_PASSWORD = os.getenv("INSTAGRAM_PASSWORD", "")

# --- Content Categories ---
CATEGORIES = [
    "watches",
    "motorcycles",
    "cars",
    "fashion",
    "geopolitics",
    "technology",
    "sports",
    "glamour",
]

# --- News Sources ---
RSS_FEEDS = {
    "watches": [
        "https://www.hodinkee.com/feed",
        "https://www.ablogtowatch.com/feed/",
        "https://www.watchtime.com/feed/",
        "https://robbreport.com/tag/watches/feed/",
    ],
    "motorcycles": [
        "https://www.motorcycle.com/feed",
        "https://ridermagazine.com/feed/",
        "https://www.cycleworld.com/feed/",
        "https://www.revzilla.com/common-tread/feed",
    ],
    "cars": [
        "https://www.topgear.com/feed/all",
        "https://www.motor1.com/rss/news/all/",
        "https://www.caranddriver.com/rss/all.xml/",
        "https://electrek.co/feed/",
    ],
    "fashion": [
        "https://www.vogue.com/feed/rss",
        "https://www.gq.com/feed/rss",
        "https://www.whowhatwear.com/rss",
        "https://www.highsnobiety.com/feed/",
    ],
    "geopolitics": [
        "https://feeds.bbci.co.uk/news/world/rss.xml",
        "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
        "https://www.aljazeera.com/xml/rss/all.xml",
        "https://www.reuters.com/rssFeed/worldNews",
    ],
    "technology": [
        "https://techcrunch.com/feed/",
        "https://www.theverge.com/rss/index.xml",
        "https://arstechnica.com/feed/",
        "https://www.wired.com/feed/rss",
    ],
    "sports": [
        "https://www.espn.com/espn/rss/news",
        "https://rss.nytimes.com/services/xml/rss/nyt/Sports.xml",
        "https://feeds.bbci.co.uk/sport/rss.xml",
    ],
    "glamour": [
        "https://www.vanityfair.com/feed/rss",
        "https://www.eonline.com/syndication/feeds/rssfeeds/topstories.xml",
        "https://www.marieclaire.com/rss/all.xml/",
    ],
}

# --- Web Sources for Scraping ---
WEB_SOURCES = {
    "watches": [
        "https://www.hodinkee.com",
        "https://www.gearpatrol.com/watches/",
    ],
    "motorcycles": [
        "https://www.motorcycle.com/new-model-preview",
        "https://www.gearpatrol.com/motorcycles/",
    ],
    "cars": [
        "https://www.topgear.com/car-news",
        "https://www.motor1.com/news/category/supercars/",
    ],
    "fashion": [
        "https://www.vogue.com/fashion",
        "https://www.whowhatwear.com/fashion/trends",
    ],
    "geopolitics": [
        "https://www.bbc.com/news/world",
        "https://www.aljazeera.com/news/",
    ],
    "technology": [
        "https://techcrunch.com/category/artificial-intelligence/",
        "https://www.theverge.com/tech",
    ],
    "sports": [
        "https://www.espn.com/",
        "https://www.bbc.com/sport",
    ],
    "glamour": [
        "https://www.vanityfair.com/style",
        "https://www.marieclaire.com/celebrity/",
    ],
}

# --- Curation Settings ---
ARTICLES_PER_CATEGORY = 5   # Fetch top N articles per category
FINAL_POST_COUNT = 5        # Curate down to N final posts
MIN_ARTICLE_LENGTH = 200    # Minimum article body length in chars

# --- Image Generation ---
IMAGE_MODEL = "dall-e-3"
IMAGE_SIZE = "1024x1024"
IMAGE_QUALITY = "hd"

# --- Posting Schedule ---
POST_TIME_HOUR = 8          # Post at 8 AM
POST_TIME_MINUTE = 0
TIMEZONE = "US/Eastern"

# --- Output ---
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
POSTS_DIR = os.path.join(OUTPUT_DIR, "posts")
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")
