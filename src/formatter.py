"""
WhatsApp Message Formatter
Formats news articles into Traditional Chinese WhatsApp messages
"""

from datetime import datetime
from typing import List, Dict
import logging


class WhatsAppFormatter:
    """Formats news articles for WhatsApp delivery"""

    def __init__(self, config: dict):
        self.config = config
        self.topics = config.get('topics', {})
        self.logger = logging.getLogger(__name__)

    def format_articles(self, articles: List[Dict]) -> str:
        """Format selected articles into WhatsApp message"""

        # Group by topic
        by_topic = {topic: [] for topic in self.topics.keys()}
        for article in articles:
            topic = article.get('topic')
            if topic and topic in by_topic:
                by_topic[topic].append(article)

        # Build message
        message = self._build_header()

        for topic, topic_articles in by_topic.items():
            if topic_articles:
                message += self._format_topic(topic, topic_articles)

        message += self._build_footer()

        return message

    def _build_header(self) -> str:
        """Build message header"""
        today = datetime.now().strftime("%Y年%m月%d日")
        header = f"📰 每日新聞摘要\n{today}\n\n"
        return header

    def _format_topic(self, topic: str, articles: List[Dict]) -> str:
        """Format articles for a specific topic"""
        topic_config = self.topics.get(topic, {})
        emoji = topic_config.get('emoji', '•')
        name_zh = topic_config.get('name_zh', topic.title())

        section = f"{emoji} {name_zh}\n"

        for article in articles:
            section += self._format_article(article)

        section += "\n"
        return section

    def _format_article(self, article: Dict) -> str:
        """Format individual article"""
        source = article.get('source', 'Unknown')
        title = article.get('title', 'No title')
        url = article.get('url', '')

        # Format: • [Source] Title
        formatted = f"• [{source}] {title}\n"

        # Optionally add URL
        if url:
            formatted += f"  {url}\n"

        return formatted

    def _build_footer(self) -> str:
        """Build message footer"""
        footer = "─\n由 OpenClaw 自動生成\n"
        return footer

    def format_for_preview(self, articles: List[Dict]) -> str:
        """Format articles for preview/debugging (more concise)"""
        preview = f"=== WhatsApp Message Preview ===\n\n"
        preview += self.format_articles(articles)
        preview += f"\n=== End Preview ===\n"
        preview += f"Total articles: {len(articles)}\n"
        return preview


def test_formatter():
    """Test formatter with sample data"""
    import yaml

    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    formatter = WhatsAppFormatter(config)

    # Sample articles
    sample_articles = [
        {
            'title': 'AI breakthrough announced by leading research lab',
            'url': 'https://example.com/ai-news',
            'source': 'CNN',
            'topic': 'technology'
        },
        {
            'title': 'Trade negotiations show significant progress',
            'url': 'https://example.com/trade',
            'source': 'Financial Times',
            'topic': 'trade'
        },
        {
            'title': 'Border conflict escalates between neighboring countries',
            'url': 'https://example.com/conflict',
            'source': 'Al Jazeera',
            'topic': 'war'
        }
    ]

    message = formatter.format_articles(sample_articles)
    print(message)


if __name__ == '__main__':
    test_formatter()
