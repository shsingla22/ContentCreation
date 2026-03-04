#!/usr/bin/env python3
"""
Daily News Curation & Social Media Posting Engine

Usage:
    python main.py                    # Full run: scrape, curate, generate images, publish
    python main.py --dry-run          # Scrape & curate only (no images, no publishing)
    python main.py --no-images        # Skip image generation
    python main.py --no-publish       # Skip publishing to social media
    python main.py --platforms twitter # Only publish to Twitter
    python main.py --schedule         # Run on a daily schedule
"""

import argparse
import logging
import sys

from config.settings import POST_TIME_HOUR, POST_TIME_MINUTE, TIMEZONE


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("curation.log"),
        ],
    )


def run_once(args):
    """Execute a single curation run."""
    from src.engine import NewsCurationEngine

    engine = NewsCurationEngine(
        skip_images=args.dry_run or args.no_images,
        skip_publish=args.dry_run or args.no_publish,
        platforms=args.platforms,
    )
    result = engine.run()

    if result["status"] == "success":
        print(f"\nCurated {result['posts_count']} posts for {result['date']}")
        for post in result["posts"].get("posts", []):
            print(f"  [{post['category']}] {post['headline']}")
    else:
        print(f"\nEngine run failed: {result.get('reason', 'unknown')}")
        sys.exit(1)


def run_scheduled():
    """Run the engine on a daily schedule."""
    import schedule
    import time
    from src.engine import NewsCurationEngine

    def daily_job():
        logging.info("Scheduled run triggered")
        engine = NewsCurationEngine()
        engine.run()

    schedule_time = f"{POST_TIME_HOUR:02d}:{POST_TIME_MINUTE:02d}"
    schedule.every().day.at(schedule_time).do(daily_job)

    logging.info(
        f"Scheduler started. Posts will be created daily at "
        f"{schedule_time} ({TIMEZONE})"
    )
    logging.info("Press Ctrl+C to stop.")

    while True:
        schedule.run_pending()
        time.sleep(60)


def main():
    parser = argparse.ArgumentParser(
        description="Daily News Curation & Social Media Posting Engine"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Scrape and curate only (no images, no publishing)",
    )
    parser.add_argument(
        "--no-images",
        action="store_true",
        help="Skip image generation",
    )
    parser.add_argument(
        "--no-publish",
        action="store_true",
        help="Skip publishing to social media",
    )
    parser.add_argument(
        "--platforms",
        nargs="+",
        choices=["twitter", "instagram"],
        default=["twitter", "instagram"],
        help="Platforms to publish to (default: both)",
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run on a daily schedule instead of once",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug logging",
    )

    args = parser.parse_args()
    setup_logging(args.verbose)

    if args.schedule:
        run_scheduled()
    else:
        run_once(args)


if __name__ == "__main__":
    main()
