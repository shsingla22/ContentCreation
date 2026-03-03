"""
Article Ranker - Uses AI to score and rank articles by viral potential.
"""

import json
import logging

from openai import OpenAI

from config.settings import OPENAI_API_KEY
from src.scrapers.rss_scraper import Article

logger = logging.getLogger(__name__)

RANKING_PROMPT = """You are a viral content strategist for a premium lifestyle social media feed
covering watches, motorcycles, cars, fashion, geopolitics, technology, sports, and glamour.

Given these articles, score each one from 0-100 on VIRAL POTENTIAL for social media.

Scoring criteria:
- TIMELINESS (0-20): How breaking/fresh is this news?
- VISUAL APPEAL (0-20): How well would this translate to eye-catching imagery?
- EMOTIONAL IMPACT (0-20): Does it provoke strong reactions (awe, outrage, excitement)?
- SHAREABILITY (0-20): Would people tag friends or repost this?
- CATEGORY DIVERSITY BONUS (0-20): Reward unique categories to ensure variety.

Return a JSON array with objects containing:
- "index": the article index (0-based)
- "score": total score (0-100)
- "reasoning": one sentence explaining the score

Articles:
{articles}

Return ONLY valid JSON. No markdown code fences."""


class ArticleRanker:
    """Ranks articles by viral potential using AI."""

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    def rank_articles(self, articles: list[Article]) -> list[Article]:
        """Score and rank articles by viral potential."""
        if not articles:
            return []

        # Prepare article summaries for the AI
        article_summaries = []
        for i, article in enumerate(articles):
            article_summaries.append({
                "index": i,
                "title": article.title,
                "category": article.category,
                "summary": article.summary[:300],
                "source": article.source,
            })

        prompt = RANKING_PROMPT.format(
            articles=json.dumps(article_summaries, indent=2)
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=4000,
            )
            scores = json.loads(response.choices[0].message.content)

            # Apply scores to articles
            score_map = {item["index"]: item["score"] for item in scores}
            for i, article in enumerate(articles):
                article.score = score_map.get(i, 0)

            # Sort by score descending
            articles.sort(key=lambda a: a.score, reverse=True)
            logger.info(
                f"Ranked {len(articles)} articles. "
                f"Top: '{articles[0].title}' (score: {articles[0].score})"
            )

        except Exception as e:
            logger.error(f"AI ranking failed: {e}. Using recency fallback.")
            articles.sort(key=lambda a: a.published, reverse=True)

        return articles
