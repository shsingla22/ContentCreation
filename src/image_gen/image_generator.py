"""
Image Generator - Creates eye-catching social media images using DALL-E 3.
Generates both square (Instagram) and landscape (Twitter) versions.
"""

import logging
import os
from datetime import date

import httpx
from openai import OpenAI

from config.settings import (
    OPENAI_API_KEY,
    IMAGE_MODEL,
    IMAGE_QUALITY,
    IMAGES_DIR,
)

logger = logging.getLogger(__name__)


class ImageGenerator:
    """Generates social media images using DALL-E 3."""

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.http_client = httpx.Client(timeout=60)

    def generate_images_for_posts(self, posts: dict) -> dict:
        """Generate images for all posts and save locally."""
        today = date.today().isoformat()
        day_dir = os.path.join(IMAGES_DIR, today)
        os.makedirs(day_dir, exist_ok=True)

        for post in posts.get("posts", []):
            post_id = post["id"]
            prompt = post.get("image_prompt", "")
            if not prompt:
                logger.warning(f"No image prompt for post {post_id}")
                continue

            # Generate square image (Instagram)
            instagram_path = os.path.join(
                day_dir, f"post_{post_id}_instagram.png"
            )
            self._generate_and_save(
                prompt, instagram_path, size="1024x1024"
            )
            post["instagram"]["image_path"] = instagram_path

            # Generate landscape image (Twitter)
            twitter_path = os.path.join(
                day_dir, f"post_{post_id}_twitter.png"
            )
            self._generate_and_save(
                prompt, twitter_path, size="1792x1024"
            )
            post["twitter"]["image_path"] = twitter_path

            logger.info(f"Generated images for post {post_id}")

        return posts

    def _generate_and_save(
        self, prompt: str, save_path: str, size: str = "1024x1024"
    ):
        """Generate a single image and save to disk."""
        try:
            response = self.client.images.generate(
                model=IMAGE_MODEL,
                prompt=prompt,
                size=size,
                quality=IMAGE_QUALITY,
                n=1,
            )
            image_url = response.data[0].url

            # Download and save
            img_response = self.http_client.get(image_url)
            img_response.raise_for_status()

            with open(save_path, "wb") as f:
                f.write(img_response.content)

            logger.info(f"Saved image: {save_path}")

        except Exception as e:
            logger.error(f"Image generation failed: {e}")

    def close(self):
        self.http_client.close()
