"""
News Aggregator Module
Fetches news from RSS feeds and web sources, filters by topic, and prevents duplicates
"""

import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import os
from pathlib import Path
import logging


class NewsAggregator:
    """Aggregates news from multiple sources and filters by topic"""

    def __init__(self, config: Dict):
        self.config = config
        self.sources = config.get('sources', {})
        self.topics = config.get('topics', {})
        self.cache_file = Path(config.get('cache', {}).get('file', 'data/cache.json'))
        self.cache_days = config.get('cache', {}).get('cleanup_days', 7)
        self.logger = logging.getLogger(__name__)

        # Ensure cache directory exists
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

        # Load cache
        self.cache = self._load_cache()

    def _load_cache(self) -> Dict:
        """Load article cache from disk"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading cache: {e}")
                return {}
        return {}

    def _save_cache(self):
        """Save article cache to disk"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving cache: {e}")

    def _cleanup_cache(self):
        """Remove cache entries older than configured days"""
        cutoff_date = datetime.now() - timedelta(days=self.cache_days)
        cutoff_str = cutoff_date.isoformat()

        original_size = len(self.cache)
        self.cache = {
            url: data for url, data in self.cache.items()
            if data.get('date', '') >= cutoff_str
        }

        removed = original_size - len(self.cache)
        if removed > 0:
            self.logger.info(f"Cleaned up {removed} old cache entries")
            self._save_cache()

    def _is_duplicate(self, article_url: str, article_date: str) -> bool:
        """Check if article already exists in cache"""
        # Create unique key from URL
        cache_key = article_url.strip()

        if cache_key in self.cache:
            # If article was seen in the last 7 days, it's a duplicate
            cached_date = datetime.fromisoformat(self.cache[cache_key].get('date', '1970-01-01'))
            article_dt = datetime.fromisoformat(article_date)
            age = datetime.now() - cached_date
            return age.days < self.cache_days

        return False

    def _add_to_cache(self, article_url: str, article_date: str, title: str, topic: str):
        """Add article to cache"""
        cache_key = article_url.strip()
        self.cache[cache_key] = {
            'url': article_url,
            'title': title,
            'topic': topic,
            'date': article_date
        }

    def _fetch_rss(self, source_name: str, source_config: Dict) -> List[Dict]:
        """Fetch articles from RSS feed"""
        articles = []
        url = source_config.get('url')

        if not url or not source_config.get('enabled'):
            return articles

        try:
            self.logger.info(f"Fetching RSS from {source_name}: {url}")
            feed = feedparser.parse(url)

            if feed.bozo and feed.bozo != 304:
                self.logger.warning(f"RSS feed has errors: {source_name}")

            for entry in feed.entries[:20]:  # Limit to 20 most recent per source
                article = {
                    'title': entry.get('title', ''),
                    'url': entry.get('link', ''),
                    'date': entry.get('published', entry.get('updated', datetime.now().isoformat())),
                    'source': source_name,
                    'summary': entry.get('summary', entry.get('description', ''))[:500]
                }
                articles.append(article)

            self.logger.info(f"Fetched {len(articles)} articles from {source_name}")

        except Exception as e:
            self.logger.error(f"Error fetching RSS from {source_name}: {e}")

        return articles

    def _fetch_china_daily(self, source_config: Dict) -> List[Dict]:
        """Fetch articles from China Daily via web scraping"""
        articles = []

        if not source_config.get('enabled'):
            return articles

        try:
            self.logger.info("Scraping China Daily...")
            url = "https://www.chinadaily.com.cn/"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find article links - adjust selector based on actual HTML structure
            article_links = soup.find_all('a', href=True)[:20]

            for link in article_links:
                href = link.get('href')
                title = link.get_text(strip=True)

                if not href or not title or len(title) < 10:
                    continue

                # Build full URL if needed
                if not href.startswith('http'):
                    href = f"https://www.chinadaily.com.cn{href}"

                article = {
                    'title': title,
                    'url': href,
                    'date': datetime.now().isoformat(),
                    'source': 'China Daily',
                    'summary': ''
                }
                articles.append(article)

            self.logger.info(f"Scraped {len(articles)} articles from China Daily")

        except Exception as e:
            self.logger.error(f"Error scraping China Daily: {e}")

        return articles

    def _classify_article(self, article: Dict) -> Optional[str]:
        """Classify article into a topic based on keywords"""
        title_lower = article.get('title', '').lower()
        summary_lower = article.get('summary', '').lower()
        text = f"{title_lower} {summary_lower}"

        # Score each topic by keyword matches
        topic_scores = {}
        for topic_name, topic_config in self.topics.items():
            keywords = topic_config.get('keywords', [])
            score = sum(1 for keyword in keywords if keyword.lower() in text)
            if score > 0:
                topic_scores[topic_name] = score

        # Return topic with highest score
        if topic_scores:
            best_topic = max(topic_scores, key=topic_scores.get)
            return best_topic

        return None

    def fetch_all_news(self) -> Dict[str, List[Dict]]:
        """Fetch news from all enabled sources and classify by topic"""
        self._cleanup_cache()

        all_articles = {topic: [] for topic in self.topics.keys()}
        all_articles_raw = []

        # Fetch from all sources
        for source_name, source_config in self.sources.items():
            if source_name == 'china_daily':
                articles = self._fetch_china_daily(source_config)
            else:
                articles = self._fetch_rss(source_name, source_config)

            all_articles_raw.extend(articles)

        self.logger.info(f"Total articles fetched: {len(all_articles_raw)}")

        # Classify and filter articles
        for article in all_articles_raw:
            # Check if duplicate
            article_date = article.get('date', datetime.now().isoformat())
            if self._is_duplicate(article['url'], article_date):
                continue

            # Classify by topic
            topic = self._classify_article(article)
            if not topic:
                continue

            article['topic'] = topic
            all_articles[topic].append(article)
            self._add_to_cache(article['url'], article_date, article['title'], topic)

        # Save updated cache
        self._save_cache()

        # Log summary
        for topic, articles in all_articles.items():
            self.logger.info(f"Topic '{topic}': {len(articles)} articles")

        return all_articles

    def select_articles(self, classified_articles: Dict[str, List[Dict]]) -> List[Dict]:
        """Select articles according to configuration limits"""
        selected = []
        limits = self.config.get('limits', {})
        max_per_topic = limits.get('max_articles_per_topic', 8)
        min_per_topic = limits.get('min_articles_per_topic', 5)
        total_target = limits.get('articles_per_day', 30)

        # First, try to get max_per_topic from each topic
        for topic, articles in classified_articles.items():
            available = min(len(articles), max_per_topic)
            selected.extend(articles[:available])

        # If we have too many, trim evenly
        if len(selected) > total_target:
            # Trim from topics with most articles
            selected = selected[:total_target]

        self.logger.info(f"Selected {len(selected)} articles for delivery")
        return selected


def test_fetch():
    """Test function to verify news fetching works"""
    import yaml

    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    aggregator = NewsAggregator(config)
    articles = aggregator.fetch_all_news()

    print("\n=== News Aggregation Test ===\n")
    for topic, topic_articles in articles.items():
        print(f"{topic.upper()}: {len(topic_articles)} articles")
        for i, article in enumerate(topic_articles[:3], 1):
            print(f"  {i}. {article['title'][:80]}...")

    selected = aggregator.select_articles(articles)
    print(f"\nTotal selected: {len(selected)}")


if __name__ == '__main__':
    test_fetch()
