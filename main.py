"""
Main Entry Point for OpenClaw News Skill
Orchestrates news aggregation, translation, and WhatsApp delivery
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path
import yaml
import schedule
import time

from src.news_aggregator import NewsAggregator
from src.translator import Translator
from src.formatter import WhatsAppFormatter
from src.hermes_client import HermesClient


class NewsSkill:
    """Main news skill orchestrator"""

    def __init__(self, config_path: str = 'config/config.yaml'):
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()

        # Initialize components
        self.aggregator = NewsAggregator(self.config)
        self.translator = Translator(self.config)
        self.formatter = WhatsAppFormatter(self.config)
        self.hermes = HermesClient(self.config)

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading config from {config_path}: {e}")
            sys.exit(1)

    def _setup_logging(self) -> logging.Logger:
        """Configure logging"""
        log_config = self.config.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', 'logs/news_skill.log')

        # Create logs directory
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)

        # Configure
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )

        return logging.getLogger(__name__)

    def run(self, dry_run: bool = False):
        """Execute the news skill workflow

        Args:
            dry_run: If True, fetch and format but don't send
        """
        self.logger.info("🚀 Starting OpenClaw News Skill")
        start_time = datetime.now()

        try:
            # 1. Fetch and classify news
            self.logger.info("Step 1: Fetching and classifying news...")
            classified_articles = self.aggregator.fetch_all_news()

            # Check if we got any articles
            total_articles = sum(len(articles) for articles in classified_articles.values())
            if total_articles == 0:
                self.logger.warning("No articles fetched. Check network and RSS sources.")
                return False

            self.logger.info(f"Fetched {total_articles} total articles")

            # 2. Select articles according to limits
            self.logger.info("Step 2: Selecting articles...")
            selected_articles = self.aggregator.select_articles(classified_articles)
            self.logger.info(f"Selected {len(selected_articles)} articles for delivery")

            # Check minimum threshold
            min_required = self.config.get('limits', {}).get('min_articles_per_topic', 5) * 4
            if len(selected_articles) < min_required:
                self.logger.warning(f"Only {len(selected_articles)} articles selected (threshold: {min_required})")

            # 3. Translate titles to Traditional Chinese
            self.logger.info("Step 3: Translating article titles...")
            for article in selected_articles:
                original_title = article.get('title', '')
                translated_title = self.translator.translate(original_title)
                article['title_translated'] = translated_title

            # 4. Format for WhatsApp
            self.logger.info("Step 4: Formatting for WhatsApp...")
            message = self.formatter.format_articles(selected_articles)

            # Preview the message
            self.logger.info(f"WhatsApp message preview:\n{message}")

            # 5. Send via Hermes
            if not dry_run:
                self.logger.info("Step 5: Sending via Hermes...")
                success = self.hermes.send_with_retry(message)

                if success:
                    self.logger.info("✅ News sent successfully!")
                else:
                    self.logger.error("❌ Failed to send news")
                    return False
            else:
                self.logger.info("🔍 Dry run mode - message not sent")

            # Log summary
            elapsed = (datetime.now() - start_time).total_seconds()
            self.logger.info(f"✨ Completed in {elapsed:.2f} seconds")
            self.logger.info(f"📊 Summary: {len(selected_articles)} articles processed")

            return True

        except Exception as e:
            self.logger.error(f"❌ Error in news skill execution: {e}", exc_info=True)
            return False


def run_once(args):
    """Run the news skill once"""
    skill = NewsSkill(args.config)
    success = skill.run(dry_run=args.dry_run)
    sys.exit(0 if success else 1)


def run_scheduled(args):
    """Run the news skill on a schedule"""
    skill = NewsSkill(args.config)

    delivery_time = skill.config.get('whatsapp', {}).get('delivery_time', '07:30')
    schedule.every().day.at(delivery_time).do(lambda: skill.run(dry_run=args.dry_run))

    print(f"📅 News Skill scheduled to run daily at {delivery_time}")
    print("Press Ctrl+C to exit...")

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\n👋 News Skill stopped")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='OpenClaw/Hermes News Skill - Daily news aggregation and WhatsApp delivery'
    )

    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='Path to configuration file'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Fetch and format but don\'t send messages'
    )

    parser.add_argument(
        '--schedule',
        action='store_true',
        help='Run continuously on a schedule (uses config delivery_time)'
    )

    parser.add_argument(
        '--test-fetch',
        action='store_true',
        help='Test news fetching only'
    )

    parser.add_argument(
        '--test-translate',
        action='store_true',
        help='Test translation only'
    )

    parser.add_argument(
        '--test-hermes',
        action='store_true',
        help='Test Hermes connection only'
    )

    args = parser.parse_args()

    # Handle test modes
    if args.test_fetch:
        from src.news_aggregator import test_fetch
        test_fetch()
        return

    if args.test_translate:
        from src.translator import test_translation
        test_translation()
        return

    if args.test_hermes:
        from src.hermes_client import test_hermes
        test_hermes()
        return

    # Run modes
    if args.schedule:
        run_scheduled(args)
    else:
        run_once(args)


if __name__ == '__main__':
    main()
