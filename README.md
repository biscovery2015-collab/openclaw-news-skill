# OpenClaw News Skill 📰

Automated news aggregation skill for OpenClaw AGI with Hermes WhatsApp integration.

## Features

- 🌍 **Global News Aggregation**: Fetches from CNN, RTHK, China Daily, Al Jazeera, All Africa, Financial Times
- 🎯 **Smart Topic Filtering**: War, Trade, Politics, Technology
- 🇭🇰 **Traditional Chinese Translation**: Multiple translation options including FREE LibreTranslate
- 📱 **WhatsApp Delivery**: Morning delivery via Hermes
- 🔄 **Duplicate Prevention**: Smart caching to avoid repeat articles
- 📅 **Automated Scheduling**: Runs daily at configured time

## Quick Start

### 1. Install Dependencies

```bash
cd news_skill
pip install -r requirements.txt
```

### 2. Configure Settings

Edit `config/config.yaml`:

```yaml
# Add your Hermes API details
whatsapp:
  hermes_api_endpoint: "YOUR_HERMES_ENDPOINT"
  hermes_api_key: "YOUR_HERMES_API_KEY"
  recipients:
    - "+852xxxxxxxx"  # Add your phone number

# Translation is FREE by default (LibreTranslate)
# No API key needed!
```

### 3. Test the Components

```bash
# Test news fetching
python main.py --test-fetch

# Test translation
python main.py --test-translate

# Test Hermes connection
python main.py --test-hermes

# Full dry run (no sending)
python main.py --dry-run
```

### 4. Run Daily Schedule

```bash
python main.py --schedule
```

## Translation Options

### 🆓 FREE: LibreTranslate (Default)
- **Cost**: Free
- **Quality**: Good
- **Setup**: No API key needed
- **Production**: Consider self-hosting for reliability

### 💰 Paid Options (Optional)

**Google Cloud Translation**
```yaml
translation:
  service: "google"
  # Get API key from https://console.cloud.google.com/
```

**OpenAI GPT-4** (Best Quality)
```yaml
translation:
  service: "openai"
  openai_api_key: "sk-..."
  # Get from https://platform.openai.com/api-keys
```

**DeepL** (Great for European languages)
```yaml
translation:
  service: "deepl"
  deepl_api_key: "..."
  # Get from https://www.deepl.com/pro-api
```

## Hermes Integration

The `hermes_client.py` file includes a template for Hermes API integration. **Please provide your Hermes API documentation** so I can customize the implementation.

Currently supports:
- REST API with bearer token authentication
- Multiple recipients
- Retry logic for reliability

### Adding Your Hermes API Docs

Once you have the Hermes API documentation, update `src/hermes_client.py`:

```python
def _send_via_hermes(self, phone_number: str, message: str) -> bool:
    # Customize based on your Hermes API specification
    payload = {
        'to': phone_number,
        'message': message,
        # Add Hermes-specific fields
    }
    # Update endpoint and headers as needed
```

## Project Structure

```
news_skill/
├── config/
│   └── config.yaml          # Configuration settings
├── src/
│   ├── __init__.py
│   ├── news_aggregator.py   # RSS feed parsing & topic filtering
│   ├── translator.py         # Translation service (multi-provider)
│   ├── formatter.py          # WhatsApp message formatting
│   ├── hermes_client.py      # Hermes/WhatsApp integration
├── data/
│   └── cache.json            # Article cache (auto-generated)
├── logs/
│   └── news_skill.log        # Activity logs (auto-generated)
├── requirements.txt
├── main.py                   # Entry point
└── README.md
```

## Configuration Options

### News Sources
```yaml
sources:
  cnn:
    enabled: true  # Set to false to disable
  rthk:
    enabled: true
  china_daily:
    enabled: true
  al_jazeera:
    enabled: true
  all_africa:
    enabled: true
  financial_times:
    enabled: true
```

### Topics & Keywords
```yaml
topics:
  war:
    keywords: ["war", "conflict", "military", ...]
  trade:
    keywords: ["trade", "economy", "market", ...]
```

### Limits
```yaml
limits:
  articles_per_day: 30
  max_articles_per_topic: 8
  min_articles_per_topic: 5
```

### Scheduling
```yaml
whatsapp:
  delivery_time: "07:30"  # 7:30 AM
  timezone: "Asia/Hong_Kong"
```

## Usage Examples

### Run Once (Manual)
```bash
python main.py
```

### Dry Run (Test without Sending)
```bash
python main.py --dry-run
```

### Scheduled (Continuous)
```bash
python main.py --schedule
```

### Custom Config File
```bash
python main.py --config /path/to/custom_config.yaml
```

## Troubleshooting

### No articles fetched
- Check internet connection
- Verify RSS feed URLs are accessible
- Check `logs/news_skill.log` for errors

### Translation not working
- LibreTranslate: Public instances may be rate-limited
- Consider self-hosting LibreTranslate or using paid option
- Check `logs/news_skill.log` for specific errors

### Hermes connection failed
- Verify API endpoint and key in config
- Check Hermes API documentation for correct format
- Test with: `python main.py --test-hermes`

## Cron Setup (Alternative to --schedule)

For Linux systems, use cron:

```bash
# Open crontab
crontab -e

# Add line to run daily at 7:30 AM
30 7 * * * cd /path/to/news_skill && /usr/bin/python3 main.py
```

## Development

### Running Tests
```bash
# Test individual components
python src/news_aggregator.py
python src/translator.py
python src/formatter.py
python src/hermes_client.py
```

### Logging
Logs are written to `logs/news_skill.log` with timestamps and severity levels.

## License

MIT License - Feel free to modify and adapt for your needs.

## Support

For Hermes integration customization, please provide your Hermes API documentation.

---

**Built for OpenClaw AGI with ❤️**
