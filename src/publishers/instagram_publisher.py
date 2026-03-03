"""
Instagram Publisher - Posts curated content to Instagram using instagrapi.
Handles photo uploads with captions and hashtags.
"""

import logging
import os

from instagrapi import Client as InstaClient
from instagrapi.exceptions import LoginRequired

from config.settings import INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD

logger = logging.getLogger(__name__)


class InstagramPublisher:
    """Publishes curated posts to Instagram."""

    def __init__(self):
        self.client = InstaClient()
        self._logged_in = False

    def login(self):
        """Authenticate with Instagram."""
        if not INSTAGRAM_USERNAME or not INSTAGRAM_PASSWORD:
            logger.error("Instagram credentials not configured")
            return False
        try:
            self.client.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
            self._logged_in = True
            logger.info(f"Logged in to Instagram as {INSTAGRAM_USERNAME}")
            return True
        except LoginRequired as e:
            logger.error(f"Instagram login failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Instagram login error: {e}")
            return False

    def publish_posts(self, posts: dict) -> list[dict]:
        """Publish all curated posts to Instagram."""
        if not self._logged_in:
            if not self.login():
                return [
                    {
                        "post_id": p["id"],
                        "platform": "instagram",
                        "status": "error",
                        "error": "Login failed",
                    }
                    for p in posts.get("posts", [])
                ]

        results = []
        for post in posts.get("posts", []):
            result = self._publish_single(post)
            results.append(result)
        return results

    def _publish_single(self, post: dict) -> dict:
        """Publish a single post to Instagram."""
        post_id = post["id"]
        ig_data = post.get("instagram", {})
        caption = ig_data.get("text", "")
        image_path = ig_data.get("image_path")

        try:
            if not image_path or not os.path.exists(image_path):
                raise FileNotFoundError(
                    f"Image not found: {image_path}"
                )

            media = self.client.photo_upload(
                path=image_path,
                caption=caption,
            )
            logger.info(
                f"Published Instagram post {post_id}: {media.pk}"
            )
            return {
                "post_id": post_id,
                "platform": "instagram",
                "status": "success",
                "media_id": str(media.pk),
            }

        except Exception as e:
            logger.error(
                f"Instagram publish failed for post {post_id}: {e}"
            )
            return {
                "post_id": post_id,
                "platform": "instagram",
                "status": "error",
                "error": str(e),
            }
