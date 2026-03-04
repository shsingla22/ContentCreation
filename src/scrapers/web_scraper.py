"""
Web Scraper - Extracts full article text from web pages for deeper analysis.
"""

import logging
from typing import Optional

import httpx
import trafilatura

from .rss_scraper import Article

logger = logging.getLogger(__name__)


class WebScraper:
    """Extracts full article content from URLs."""

    def __init__(self):
        self.client = httpx.Client(
            timeout=30,
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
            },
        )

    def enrich_article(self, article: Article) -> Article:
        """Fetch full text for an article and attach it."""
        try:
            full_text = self._extract_text(article.url)
            if full_text:
                article.full_text = full_text
        except Exception as e:
            logger.warning(f"Could not enrich article {article.url}: {e}")
        return article

    def enrich_articles(self, articles: list[Article]) -> list[Article]:
        """Enrich a batch of articles with full text."""
        enriched = []
        for article in articles:
            enriched.append(self.enrich_article(article))
        return enriched

    def _extract_text(self, url: str) -> Optional[str]:
        """Extract main text content from a URL using trafilatura."""
        try:
            response = self.client.get(url)
            response.raise_for_status()
            text = trafilatura.extract(
                response.text,
                include_comments=False,
                include_tables=False,
            )
            return text
        except Exception as e:
            logger.error(f"Text extraction failed for {url}: {e}")
            return None

    def close(self):
        self.client.close()
