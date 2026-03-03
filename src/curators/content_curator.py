"""
Content Curator - Takes ranked articles and generates social media post content
with platform-specific formatting for Twitter and Instagram.
"""

import json
import logging
from datetime import date

from openai import OpenAI

from config.settings import OPENAI_API_KEY, FINAL_POST_COUNT
from src.scrapers.rss_scraper import Article

logger = logging.getLogger(__name__)

CURATION_PROMPT = """You are an elite social media content creator for a premium lifestyle brand.
Your posts consistently go viral across watches, motorcycles, cars, fashion, geopolitics,
technology, sports, and glamour.

Create {count} social media posts from these top-ranked articles.

RULES:
1. Each post MUST cover a DIFFERENT category for variety.
2. Twitter posts: max 280 chars. Punchy, provocative, use line breaks. Include 3-5 hashtags.
3. Instagram posts: 150-300 words. Storytelling format. Use -- for bullet points (not emojis).
   Include a call-to-action. 8-12 hashtags at the end.
4. Include an image generation prompt for each post (for DALL-E 3).
   - NEVER include real people's faces or names in image prompts.
   - Focus on objects, products, infographics, mood boards, silhouettes.
5. Make posts CATCHY. Use power words. Create curiosity gaps. Be bold.
6. Every post needs alt_text for accessibility.

Articles (ranked by viral potential):
{articles}

Return valid JSON with this structure:
{{
  "posts": [
    {{
      "id": 1,
      "category": "category name",
      "headline": "article headline adapted for social",
      "source_url": "original article url",
      "twitter": {{
        "text": "the tweet text with hashtags",
        "alt_text": "image description for accessibility"
      }},
      "instagram": {{
        "text": "the instagram caption",
        "alt_text": "image description for accessibility"
      }},
      "image_prompt": "DALL-E 3 prompt for the post image"
    }}
  ]
}}

Return ONLY valid JSON. No markdown code fences."""


class ContentCurator:
    """Generates platform-specific social media content from ranked articles."""

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    def curate(self, ranked_articles: list[Article]) -> dict:
        """Generate curated social media posts from ranked articles."""
        # Ensure category diversity: pick top article from each category
        diverse_articles = self._ensure_diversity(ranked_articles)

        article_data = []
        for article in diverse_articles:
            article_data.append({
                "title": article.title,
                "url": article.url,
                "summary": article.summary,
                "full_text": (article.full_text or "")[:1000],
                "category": article.category,
                "source": article.source,
                "score": article.score,
            })

        prompt = CURATION_PROMPT.format(
            count=FINAL_POST_COUNT,
            articles=json.dumps(article_data, indent=2),
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=6000,
            )
            content = response.choices[0].message.content
            posts = json.loads(content)
            posts["date"] = date.today().isoformat()
            logger.info(f"Curated {len(posts.get('posts', []))} posts")
            return posts

        except Exception as e:
            logger.error(f"Content curation failed: {e}")
            raise

    def _ensure_diversity(self, articles: list[Article]) -> list[Article]:
        """Select top articles ensuring each category is represented."""
        seen_categories = set()
        diverse = []

        for article in articles:
            if article.category not in seen_categories:
                diverse.append(article)
                seen_categories.add(article.category)
            if len(diverse) >= FINAL_POST_COUNT:
                break

        # If we don't have enough categories, fill with top remaining
        if len(diverse) < FINAL_POST_COUNT:
            for article in articles:
                if article not in diverse:
                    diverse.append(article)
                if len(diverse) >= FINAL_POST_COUNT:
                    break

        return diverse[:FINAL_POST_COUNT]
