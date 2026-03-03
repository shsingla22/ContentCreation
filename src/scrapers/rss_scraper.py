"""
RSS Feed Scraper - Fetches and parses articles from RSS feeds across all categories.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

import feedparser
import httpx

from config.settings import RSS_FEEDS, ARTICLES_PER_CATEGORY

logger = logging.getLogger(__name__)


class Article:
    """Represents a scraped news article."""

    def __init__(
        self,
        title: str,
        url: str,
        summary: str,
        category: str,
        source: str,
        published: Optional[datetime] = None,
        image_url: Optional[str] = None,
    ):
        self.title = title
        self.url = url
        self.summary = summary
        self.category = category
        self.source = source
        self.published = published or datetime.now()
        self.image_url = image_url
        self.full_text: Optional[str] = None
        self.score: float = 0.0

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "url": self.url,
            "summary": self.summary,
            "category": self.category,
            "source": self.source,
            "published": self.published.isoformat(),
            "image_url": self.image_url,
            "score": self.score,
        }

    def __repr__(self) -> str:
        return f"Article(title='{self.title[:50]}...', category='{self.category}')"


class RSSScaper:
    """Fetches articles from configured RSS feeds."""

    def __init__(self):
        self.client = httpx.Client(timeout=30, follow_redirects=True)

    def fetch_all_categories(self) -> list[Article]:
        """Fetch articles from all configured RSS feed categories."""
        all_articles = []
        for category, feeds in RSS_FEEDS.items():
            logger.info(f"Fetching RSS feeds for category: {category}")
            category_articles = self._fetch_category(category, feeds)
            all_articles.extend(category_articles)
            logger.info(
                f"  Found {len(category_articles)} articles in {category}"
            )
        logger.info(f"Total articles fetched from RSS: {len(all_articles)}")
        return all_articles

    def fetch_category(self, category: str) -> list[Article]:
        """Fetch articles for a single category."""
        feeds = RSS_FEEDS.get(category, [])
        if not feeds:
            logger.warning(f"No RSS feeds configured for category: {category}")
            return []
        return self._fetch_category(category, feeds)

    def _fetch_category(
        self, category: str, feeds: list[str]
    ) -> list[Article]:
        """Internal: fetch and parse feeds for a category."""
        articles = []
        cutoff = datetime.now() - timedelta(hours=48)

        for feed_url in feeds:
            try:
                parsed = self._parse_feed(feed_url)
                for entry in parsed:
                    article = self._entry_to_article(entry, category, feed_url)
                    if article and article.published >= cutoff:
                        articles.append(article)
            except Exception as e:
                logger.error(f"Error fetching {feed_url}: {e}")

        # Sort by recency and return top N
        articles.sort(key=lambda a: a.published, reverse=True)
        return articles[:ARTICLES_PER_CATEGORY]

    def _parse_feed(self, feed_url: str) -> list:
        """Parse an RSS feed URL and return entries."""
        try:
            response = self.client.get(feed_url)
            response.raise_for_status()
            feed = feedparser.parse(response.text)
            return feed.entries
        except Exception as e:
            logger.error(f"Failed to parse feed {feed_url}: {e}")
            return []

    def _entry_to_article(
        self, entry: dict, category: str, feed_url: str
    ) -> Optional[Article]:
        """Convert a feedparser entry to an Article object."""
        title = entry.get("title", "").strip()
        link = entry.get("link", "").strip()
        if not title or not link:
            return None

        summary = entry.get("summary", entry.get("description", ""))
        # Strip HTML tags from summary
        if summary:
            import re
            summary = re.sub(r"<[^>]+>", "", summary).strip()

        # Parse published date
        published = None
        for date_field in ("published_parsed", "updated_parsed"):
            parsed_time = entry.get(date_field)
            if parsed_time:
                try:
                    from time import mktime
                    published = datetime.fromtimestamp(mktime(parsed_time))
                except (ValueError, OverflowError):
                    pass
                break
        if not published:
            published = datetime.now()

        # Extract image URL if available
        image_url = None
        media = entry.get("media_content", [])
        if media and isinstance(media, list):
            image_url = media[0].get("url")
        if not image_url:
            enclosures = entry.get("enclosures", [])
            for enc in enclosures:
                if enc.get("type", "").startswith("image/"):
                    image_url = enc.get("href")
                    break

        # Extract source domain
        from urllib.parse import urlparse
        source = urlparse(feed_url).netloc

        return Article(
            title=title,
            url=link,
            summary=summary[:500],
            category=category,
            source=source,
            published=published,
            image_url=image_url,
        )

    def close(self):
        self.client.close()
