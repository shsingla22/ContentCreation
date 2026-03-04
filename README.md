# News Curation Engine

Automated daily news curation and social media posting engine. Scrapes top articles across **watches, motorcycles, cars, fashion, geopolitics, technology, sports, and glamour**, ranks them by viral potential using AI, generates eye-catching images, and posts to Twitter and Instagram every morning.

## Architecture

```
main.py                    # CLI entry point
src/
  engine.py                # Main orchestrator pipeline
  scrapers/
    rss_scraper.py         # RSS feed collection (30+ feeds)
    web_scraper.py         # Full article text extraction
  curators/
    article_ranker.py      # AI-powered viral potential scoring
    content_curator.py     # Platform-specific post generation
  image_gen/
    image_generator.py     # DALL-E 3 image creation
  publishers/
    twitter_publisher.py   # Twitter/X v2 API posting
    instagram_publisher.py # Instagram posting via instagrapi
config/
  settings.py              # All configuration & API keys
output/
  posts/                   # Daily curated post JSON files
  images/                  # Generated images by date
```

## Pipeline

1. **Scrape** - Fetches articles from 30+ RSS feeds across 8 categories
2. **Enrich** - Extracts full article text for deeper analysis
3. **Rank** - AI scores each article 0-100 on viral potential (timeliness, visual appeal, emotional impact, shareability)
4. **Curate** - Generates platform-optimized posts (Twitter 280-char punchy, Instagram storytelling with CTAs)
5. **Image Gen** - Creates custom images via DALL-E 3 (square for IG, landscape for Twitter)
6. **Publish** - Posts to Twitter and Instagram with images, alt text, and hashtags

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API keys
cp .env.example .env
# Edit .env with your keys

# 3. Dry run (scrape + curate, no images or publishing)
python main.py --dry-run

# 4. Full run
python main.py

# 5. Run on a daily schedule
python main.py --schedule
```

## CLI Options

| Flag | Description |
|------|-------------|
| `--dry-run` | Scrape & curate only (no images, no publishing) |
| `--no-images` | Skip DALL-E image generation |
| `--no-publish` | Skip social media posting |
| `--platforms twitter instagram` | Choose which platforms to post to |
| `--schedule` | Run daily at configured time |
| `--verbose` / `-v` | Enable debug logging |

## Deployment Options

### Cron Job (simplest)
```bash
chmod +x scripts/setup_cron.sh
./scripts/setup_cron.sh
```

### Docker
```bash
chmod +x scripts/run_docker.sh
./scripts/run_docker.sh           # Dry run
./scripts/run_docker.sh --schedule # Scheduled
```

### Cloud (AWS/GCP)
Use the Docker image with a scheduled task (ECS Scheduled Task, Cloud Run Job, etc.)

## Required API Keys

| Service | Purpose | Get Key |
|---------|---------|---------|
| OpenAI | Article ranking, content curation, DALL-E images | [platform.openai.com](https://platform.openai.com) |
| Twitter/X | Post tweets with images | [developer.twitter.com](https://developer.twitter.com) |
| Instagram | Post photos with captions | Account credentials for instagrapi |

## Categories Covered

Watches, Motorcycles, Cars, Fashion, Geopolitics, Technology, Sports, Glamour

Each daily run selects the **5 best articles** ensuring category diversity for maximum feed variety.
