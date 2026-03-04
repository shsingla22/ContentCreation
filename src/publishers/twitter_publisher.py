"""
Twitter/X Publisher - Posts curated content to Twitter using the v2 API.
Handles media upload, tweet creation, and thread management.
"""

import logging
import os

import tweepy

from config.settings import (
    TWITTER_API_KEY,
    TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN,
    TWITTER_ACCESS_SECRET,
    TWITTER_BEARER_TOKEN,
)

logger = logging.getLogger(__name__)


class TwitterPublisher:
    """Publishes curated posts to Twitter/X."""

    def __init__(self):
        # v2 client for creating tweets
        self.client = tweepy.Client(
            bearer_token=TWITTER_BEARER_TOKEN,
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_SECRET,
        )
        # v1.1 API for media uploads (v2 doesn't support media upload yet)
        auth = tweepy.OAuth1UserHandler(
            TWITTER_API_KEY,
            TWITTER_API_SECRET,
            TWITTER_ACCESS_TOKEN,
            TWITTER_ACCESS_SECRET,
        )
        self.api_v1 = tweepy.API(auth)

    def publish_posts(self, posts: dict) -> list[dict]:
        """Publish all curated posts to Twitter."""
        results = []
        for post in posts.get("posts", []):
            result = self._publish_single(post)
            results.append(result)
        return results

    def _publish_single(self, post: dict) -> dict:
        """Publish a single post to Twitter with image."""
        post_id = post["id"]
        twitter_data = post.get("twitter", {})
        text = twitter_data.get("text", "")
        image_path = twitter_data.get("image_path")
        alt_text = twitter_data.get("alt_text", "")

        try:
            media_id = None
            if image_path and os.path.exists(image_path):
                media = self.api_v1.media_upload(filename=image_path)
                if alt_text:
                    self.api_v1.create_media_metadata(
                        media.media_id, alt_text=alt_text
                    )
                media_id = media.media_id

            tweet_params = {"text": text}
            if media_id:
                tweet_params["media_ids"] = [media_id]

            response = self.client.create_tweet(**tweet_params)
            tweet_id = response.data["id"]
            logger.info(
                f"Published tweet for post {post_id}: {tweet_id}"
            )
            return {
                "post_id": post_id,
                "platform": "twitter",
                "status": "success",
                "tweet_id": tweet_id,
            }

        except Exception as e:
            logger.error(f"Twitter publish failed for post {post_id}: {e}")
            return {
                "post_id": post_id,
                "platform": "twitter",
                "status": "error",
                "error": str(e),
            }
