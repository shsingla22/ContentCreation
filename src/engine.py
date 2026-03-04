"""
News Curation Engine - Main orchestrator that runs the full pipeline:
1. Scrape articles from RSS feeds
2. Enrich with full text
3. Rank by viral potential using AI
4. Curate into social media posts
5. Generate images
6. Publish to Twitter & Instagram
"""

import json
import logging
import os
from datetime import date

from config.settings import POSTS_DIR
from src.scrapers.rss_scraper import RSSScaper
from src.scrapers.web_scraper import WebScraper
from src.curators.article_ranker import ArticleRanker
from src.curators.content_curator import ContentCurator
from src.image_gen.image_generator import ImageGenerator
from src.publishers.twitter_publisher import TwitterPublisher
from src.publishers.instagram_publisher import InstagramPublisher

logger = logging.getLogger(__name__)


class NewsCurationEngine:
    """Orchestrates the entire news curation pipeline."""

    def __init__(
        self,
        skip_images: bool = False,
        skip_publish: bool = False,
        platforms: list[str] | None = None,
    ):
        self.skip_images = skip_images
        self.skip_publish = skip_publish
        self.platforms = platforms or ["twitter", "instagram"]

    def run(self) -> dict:
        """Execute the full curation pipeline."""
        logger.info("=" * 60)
        logger.info("NEWS CURATION ENGINE - Starting daily run")
        logger.info("=" * 60)

        # Step 1: Scrape articles
        logger.info("[1/6] Scraping RSS feeds...")
        rss = RSSScaper()
        articles = rss.fetch_all_categories()
        rss.close()
        logger.info(f"  Collected {len(articles)} articles")

        if not articles:
            logger.error("No articles found. Aborting.")
            return {"status": "error", "reason": "no_articles"}

        # Step 2: Enrich top candidates with full text
        logger.info("[2/6] Enriching articles with full text...")
        web = WebScraper()
        # Only enrich top 20 to save time
        top_candidates = articles[:20]
        enriched = web.enrich_articles(top_candidates)
        web.close()
        logger.info(f"  Enriched {len(enriched)} articles")

        # Step 3: Rank by viral potential
        logger.info("[3/6] Ranking articles by viral potential...")
        ranker = ArticleRanker()
        ranked = ranker.rank_articles(enriched)
        logger.info(f"  Top article: '{ranked[0].title}' (score: {ranked[0].score})")

        # Step 4: Curate social media posts
        logger.info("[4/6] Curating social media posts...")
        curator = ContentCurator()
        posts = curator.curate(ranked)
        logger.info(f"  Created {len(posts.get('posts', []))} posts")

        # Step 5: Generate images
        if not self.skip_images:
            logger.info("[5/6] Generating images...")
            img_gen = ImageGenerator()
            posts = img_gen.generate_images_for_posts(posts)
            img_gen.close()
        else:
            logger.info("[5/6] Skipping image generation")

        # Save posts to disk
        self._save_posts(posts)

        # Step 6: Publish
        results = {"twitter": [], "instagram": []}
        if not self.skip_publish:
            logger.info("[6/6] Publishing to social media...")
            if "twitter" in self.platforms:
                twitter = TwitterPublisher()
                results["twitter"] = twitter.publish_posts(posts)
            if "instagram" in self.platforms:
                ig = InstagramPublisher()
                results["instagram"] = ig.publish_posts(posts)
        else:
            logger.info("[6/6] Skipping publishing (dry run)")

        logger.info("=" * 60)
        logger.info("NEWS CURATION ENGINE - Run complete!")
        logger.info("=" * 60)

        return {
            "status": "success",
            "date": date.today().isoformat(),
            "posts_count": len(posts.get("posts", [])),
            "posts": posts,
            "publish_results": results,
        }

    def _save_posts(self, posts: dict):
        """Save curated posts JSON to the output directory."""
        os.makedirs(POSTS_DIR, exist_ok=True)
        filename = f"{date.today().isoformat()}_curated_posts.json"
        filepath = os.path.join(POSTS_DIR, filename)
        with open(filepath, "w") as f:
            json.dump(posts, f, indent=2)
        logger.info(f"Saved posts to {filepath}")
