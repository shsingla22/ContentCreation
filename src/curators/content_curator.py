"""
Content Curator - Takes ranked articles and generates STORY-DRIVEN social media
posts. Each post tells a narrative — the founding myth, the human drama, the
heritage — not just a news summary. Posts include real images, source links for
deep reading, and platform-specific formatting for Twitter and Instagram.
"""

import json
import logging
from datetime import date

from openai import OpenAI

from config.settings import OPENAI_API_KEY, FINAL_POST_COUNT
from src.scrapers.rss_scraper import Article

logger = logging.getLogger(__name__)

STORY_RESEARCH_PROMPT = """You are a world-class investigative journalist and storyteller.

Given this article, research and return the DEEP STORY behind it — not just what
happened, but WHY it matters, WHO made it happen, and WHAT came before.

Article:
{article}

Find and return:
1. THE FOUNDING STORY — who created this brand/technology/movement? What's their
   origin story? Were they a dropout, an immigrant, a war hero?
2. THE HISTORICAL ARC — key moments that led to this news. Wars, bankruptcies,
   rivalries, comebacks.
3. FASCINATING ANECDOTES — specific quotes, moments, details that make the story
   human. Named people, specific dates, exact numbers.
4. THE CULTURAL SIGNIFICANCE — why does this matter beyond the headline?
5. REAL IMAGE URLs — actual https URLs to photographs from news articles,
   manufacturer press pages, or editorial photography. These must be real,
   linkable image URLs from published articles.
6. DEEP READ LINKS — 3-5 source article URLs for readers who want more.

Return as JSON:
{{
  "story_angle": "one sentence pitch for the narrative",
  "founding_story": "paragraph about the founder/creator",
  "historical_arc": "paragraph about the journey to this moment",
  "key_anecdotes": ["anecdote 1", "anecdote 2", "anecdote 3"],
  "cultural_significance": "paragraph about why it matters",
  "image_urls": [
    {{"url": "https://...", "alt_text": "description", "caption": "short caption"}}
  ],
  "deep_read_links": [
    {{"title": "Article title (Publication)", "url": "https://..."}}
  ]
}}

Return ONLY valid JSON."""

CURATION_PROMPT = """You are an elite social media storyteller. You don't summarize
news — you NARRATE stories. Your posts read like the opening of a documentary.

Using the article and its deep story research, create a social media post.

Article + Research:
{article_with_story}

RULES:
1. TELL A STORY. Start with a hook that grabs attention. Use the founding myth,
   the human drama, the historical arc. Make readers feel something.
2. Twitter: Can be a thread (multiple tweets). First tweet is the hook. Use line
   breaks for pacing. Include specific numbers, dates, names. 3-5 hashtags at end.
3. Instagram: 200-400 words. Narrative structure — setup, conflict, resolution.
   Use -- for lists. End with a call to action. 8-12 hashtags at end.
4. Include REAL image URLs from the research (not generated images).
5. Include deep_read_links for each post.
6. NO emojis. Use punctuation and line breaks for emphasis.
7. Every image needs alt_text for accessibility.

Return valid JSON:
{{
  "id": {post_id},
  "category": "category name",
  "story_angle": "the narrative hook in one sentence",
  "twitter": {{
    "text": "the full tweet/thread text with hashtags",
    "images": [
      {{"url": "real image URL", "alt_text": "description", "caption": "short caption"}}
    ],
    "hashtags": "#Tag1 #Tag2 #Tag3"
  }},
  "instagram": {{
    "text": "the full instagram caption — storytelling format",
    "images": [
      {{"url": "real image URL", "alt_text": "description", "caption": "short caption"}}
    ],
    "hashtags": "#Tag1 #Tag2 #Tag3 ..."
  }},
  "deep_read_links": [
    {{"title": "Article Title (Publication)", "url": "https://..."}}
  ]
}}

Return ONLY valid JSON. No markdown code fences."""


class ContentCurator:
    """Generates story-driven social media content from ranked articles."""

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    def curate(self, ranked_articles: list[Article]) -> dict:
        """Generate story-driven social media posts from ranked articles."""
        diverse_articles = self._ensure_diversity(ranked_articles)

        posts = []
        for i, article in enumerate(diverse_articles):
            # Step 1: Deep story research
            story_research = self._research_story(article)

            # Step 2: Generate narrative post
            post = self._generate_narrative_post(article, story_research, i + 1)
            if post:
                posts.append(post)

        result = {
            "date": date.today().isoformat(),
            "curation_philosophy": (
                "Each post tells a real story — the human drama, the heritage, "
                "the 'why it matters' — not just news. Every post includes real "
                "images, source links for deep reading, and narrative hooks "
                "designed for maximum engagement."
            ),
            "posts": posts,
        }
        logger.info(f"Curated {len(posts)} story-driven posts")
        return result

    def _research_story(self, article: Article) -> dict:
        """Use AI to research the deep story behind an article."""
        article_data = {
            "title": article.title,
            "url": article.url,
            "summary": article.summary,
            "full_text": (article.full_text or "")[:2000],
            "category": article.category,
            "source": article.source,
        }

        prompt = STORY_RESEARCH_PROMPT.format(
            article=json.dumps(article_data, indent=2)
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a research journalist. Find the deep "
                            "story behind headlines. Return factual, specific, "
                            "narrative-rich research with real URLs."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.5,
                max_tokens=3000,
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            logger.warning(f"Story research failed for '{article.title}': {e}")
            return {}

    def _generate_narrative_post(
        self, article: Article, story: dict, post_id: int
    ) -> dict | None:
        """Generate a story-driven social media post."""
        combined = {
            "article": {
                "title": article.title,
                "url": article.url,
                "summary": article.summary,
                "full_text": (article.full_text or "")[:2000],
                "category": article.category,
            },
            "story_research": story,
        }

        prompt = CURATION_PROMPT.format(
            article_with_story=json.dumps(combined, indent=2),
            post_id=post_id,
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=4000,
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            logger.error(f"Post generation failed for '{article.title}': {e}")
            return None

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

        if len(diverse) < FINAL_POST_COUNT:
            for article in articles:
                if article not in diverse:
                    diverse.append(article)
                if len(diverse) >= FINAL_POST_COUNT:
                    break

        return diverse[:FINAL_POST_COUNT]
