# Function Reference Guide

## Quick Function Summary

### 🔍 `finalScrape.py` - Core Scraper Functions

| Function | Purpose | Key Parameters | Returns |
|----------|---------|----------------|---------|
| `FTResearchScraper.__init__(headless, use_profile)` | Initialize Chrome driver | `headless=False`, `use_profile=True` | Scraper instance |
| `login(email, password)` | Authenticate to FT | Email, password strings | `bool` success |
| `search_articles_deep(query, target_articles)` | Multi-page search | Query string, target count | List of article metadata dicts |
| `scrape_article(url)` | Extract full article | Article URL | Article dict with content |
| `collect_dataset(query, target_articles, rate_limit)` | Full workflow | Query, count, delay seconds | Complete dataset list |
| `smart_wait(min_sec, max_sec)` | Anti-detection delay | Min/max seconds | None (sleeps) |
| `accept_cookies()` | Handle cookie banners | None | None |
| `DataStorage.save_json(data, filename)` | Save to JSON | Data list, filename | File path |
| `DataStorage.save_csv(data, filename)` | Save to CSV | Data list, filename | File path |
| `DataStorage.save_sqlite(data, topic_name)` | Save to SQLite | Data list, topic name | DB path |
| `DataStorage.save_all(data, topic_name)` | Save all formats | Data list, topic name | None |
| `TrendAnalyzer.analyze_sentiment()` | Sentiment over time | None (uses loaded articles) | pandas DataFrame |
| `TrendAnalyzer.extract_themes(top_n)` | Top keywords | Number of themes (30) | List of (word, count) tuples |
| `TrendAnalyzer.analyze_timeline()` | Article volume trends | None | pandas Series (weekly) |
| `TrendAnalyzer.generate_report(storage, topic_name)` | Full analytics | Storage instance, topic | Report dict, sentiment_df, timeline |
| `TrendAnalyzer.visualize(sentiment_df, timeline, storage, topic)` | Create charts | DataFrames, storage, topic | None (saves PNG) |

---

### 🤖 `llmEnhancedFinancialWebScraper.py` - AI Analysis Functions

| Function | Purpose | Key Parameters | Returns |
|----------|---------|----------------|---------|
| `FinBERTAnalyzer.__init__()` | Load FinBERT model | None | Analyzer instance |
| `analyze_text(text, max_length)` | Analyze text chunk | Text, max length (512) | Sentiment dict |
| `analyze_article(article)` | Full article analysis | Article dict | Sentiment dict with scores |
| `FinancialLLMAgent.__init__(provider, api_key)` | Initialize LLM | 'anthropic'/'openai', API key | Agent instance |
| `analyze_article(article, research_focus)` | Deep AI analysis | Article dict, focus string | Structured analysis dict |
| `HybridFinancialAnalyzer.__init__(llm_provider, llm_api_key)` | Initialize hybrid | Provider, API key (optional) | Analyzer instance |
| `analyze_bulk(articles, progress_callback)` | FinBERT on all articles | Articles list, callback fn | Articles with finbert_analysis |
| `analyze_deep(articles, research_focus, max_articles)` | LLM on key articles | Articles, focus, max (10) | Articles with llm_analysis |
| `generate_comparative_report(articles, save_to)` | Aggregate insights | Articles, output path | Report dict |

**FinBERT Output Schema:**
```python
{
  'label': 'positive' | 'negative' | 'neutral',
  'scores': {
    'positive': 0.0-1.0,
    'negative': 0.0-1.0,
    'neutral': 0.0-1.0
  },
  'confidence': 0.0-1.0,
  'sentiment_score': -1.0 to 1.0  # normalized
}
```

**LLM Analysis Output Schema:**
```python
{
  'sentiment_analysis': {
    'overall_sentiment': -1.0 to 1.0,
    'confidence': 0.0-1.0,
    'reasoning': str,
    'by_aspect': {
      'economic_policy': -1.0 to 1.0,
      'market_impact': -1.0 to 1.0,
      'social_impact': -1.0 to 1.0,
      'political_stability': -1.0 to 1.0
    }
  },
  'entity_extraction': {
    'key_actors': [str],
    'economic_indicators': [str],
    'locations': [str],
    'time_periods': [str]
  },
  'thematic_analysis': {
    'main_themes': [str],
    'causal_chains': [{'cause': str, 'effect': str}],
    'comparisons': [str]
  },
  'framing_analysis': {
    'narrative_frame': str,
    'perspective': str,
    'proposed_solutions': [str],
    'blame_attribution': str
  },
  'research_relevance': {
    'black_swan_indicators': [str],
    'systemic_risk_factors': [str],
    'emerging_market_patterns': [str],
    'key_quotes': [str]
  }
}
```

---

### 🔗 `integration_pipeline.py` - Integration Functions

| Function | Purpose | When to Use |
|----------|---------|-------------|
| `method1_direct_import()` | Scrape → Analyze in one run | New research from scratch |
| `method2_load_from_files()` | Load existing → Analyze all | Batch process collected data |
| `method3_topic_by_topic()` | Analyze each topic separately | Comparative research |
| `method4_simple()` | Quick single-file analysis | Fast sentiment on one dataset |

---

### 📰 `news_scraper.py` - Multi-Source Functions

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `ReutersScraper.search(query, max_articles)` | Search Reuters RSS | Query, max (50) | Articles list |
| `CNBCScraper.search(query, max_articles)` | Search CNBC RSS | Query, max (50) | Articles list |
| `YahooFinanceScraper.search(query, max_articles)` | Search Yahoo RSS | Query, max (50) | Articles list |
| `NewsAPIScraper.search(query, api_key, max_articles)` | Search NewsAPI | Query, key, max (50) | Articles list |

**Streamlit app:** `streamlit run news_scraper.py`

---

## Common Usage Patterns

### Pattern 1: Full Research Workflow
```python
from finalScrape import FTResearchScraper, DataStorage

# Initialize
scraper = FTResearchScraper(headless=False)
storage = DataStorage('my_research')

# Login
scraper.login('email@example.com', 'password')

# Collect data
dataset = scraper.collect_dataset(
    query='Venezuela economic crisis',
    target_articles=50,
    rate_limit=5
)

# Save
storage.save_all(dataset, 'Venezuela_crisis')

# Cleanup
scraper.close()
```

### Pattern 2: AI Analysis Only
```python
from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
import json

# Load existing data
with open('Venezuela_crisis_dataset.json') as f:
    articles = json.load(f)

# Initialize analyzer (FinBERT only)
analyzer = HybridFinancialAnalyzer()

# Analyze all articles
results = analyzer.analyze_bulk(articles)

# Save
with open('Venezuela_finbert.json', 'w') as f:
    json.dump(results, f, indent=2)
```

### Pattern 3: Deep LLM Analysis
```python
from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
import json

# Load data
with open('Venezuela_crisis_dataset.json') as f:
    articles = json.load(f)

# Initialize with API key
analyzer = HybridFinancialAnalyzer(
    llm_provider='anthropic',
    llm_api_key='sk-ant-...'
)

# FinBERT first (all articles)
analyzed = analyzer.analyze_bulk(articles)

# LLM deep dive (10 key articles)
deep = analyzer.analyze_deep(
    analyzed,
    research_focus='Focus on systemic risk and contagion',
    max_articles=10
)

# Generate report
report = analyzer.generate_comparative_report(
    deep,
    save_to='Venezuela_llm_report.json'
)
```

### Pattern 4: Multi-Source Collection
```python
from news_scraper import ReutersScraper, CNBCScraper, YahooFinanceScraper

query = 'Venezuela economic crisis'

# Collect from multiple sources
reuters_articles = ReutersScraper.search(query, 30)
cnbc_articles = CNBCScraper.search(query, 30)
yahoo_articles = YahooFinanceScraper.search(query, 30)

# Combine
all_articles = reuters_articles + cnbc_articles + yahoo_articles

# Save
import json
with open('multi_source_articles.json', 'w') as f:
    json.dump(all_articles, f, indent=2)
```

---

## Error Handling Best Practices

### Safe Scraping
```python
from finalScrape import FTResearchScraper
import time

scraper = FTResearchScraper()

try:
    if scraper.login(email, password):
        dataset = scraper.collect_dataset(
            query='test',
            target_articles=10,
            rate_limit=5  # Longer delays = safer
        )
    else:
        print("Login failed")
except KeyboardInterrupt:
    print("Interrupted by user")
except Exception as e:
    print(f"Error: {e}")
finally:
    scraper.close()  # Always cleanup
```

### Retry Logic (Recommended)
```python
import time
from selenium.common.exceptions import TimeoutException

def scrape_with_retry(scraper, url, max_retries=3):
    for attempt in range(max_retries):
        try:
            return scraper.scrape_article(url)
        except TimeoutException:
            if attempt < max_retries - 1:
                wait = 2 ** attempt  # Exponential backoff
                print(f"Timeout, retrying in {wait}s...")
                time.sleep(wait)
            else:
                print(f"Failed after {max_retries} attempts")
                return None
```

---

## Performance Tips

### 1. FinBERT Performance
- Runs on CPU: ~1-2 seconds/article
- Runs on GPU: ~0.1-0.3 seconds/article
- Enable GPU: `export CUDA_VISIBLE_DEVICES=0`

### 2. LLM Cost Optimization
```python
# Bad: Analyze all 100 articles with LLM
# Cost: 100 * $0.15 = $15

# Good: FinBERT on all, LLM on 10 key articles
# Cost: $0 + 10 * $0.15 = $1.50
analyzer = HybridFinancialAnalyzer(llm_api_key=key)
analyzed = analyzer.analyze_bulk(articles)  # Free
deep = analyzer.analyze_deep(analyzed, max_articles=10)  # $1.50
```

### 3. Scraping Speed
```python
# Slow: Sequential scraping
for url in urls:
    article = scraper.scrape_article(url)
    time.sleep(5)  # 100 articles = 500 seconds

# Fast: Batch with shorter delays
scraper.collect_dataset(
    query='topic',
    target_articles=100,
    rate_limit=3  # 100 articles = 300 seconds
)
```

### 4. Storage Efficiency
```python
# Save large datasets
storage = DataStorage('research')

# JSON: Human-readable, large files
storage.save_json(data, 'dataset.json')  # ~1 MB

# CSV: Spreadsheet-compatible, medium files
storage.save_csv(data, 'dataset.csv')  # ~500 KB

# SQLite: Queryable, compressed
storage.save_sqlite(data, 'topic')  # ~200 KB, supports SQL
```

---

## Security Checklist

- [ ] Never commit credentials to Git
- [ ] Use `.env` file for secrets
- [ ] Add `.env` to `.gitignore`
- [ ] Validate user input (prevent injection)
- [ ] Use HTTPS only
- [ ] Implement rate limiting
- [ ] Add request timeouts
- [ ] Handle authentication errors gracefully
- [ ] Log security events
- [ ] Rotate API keys regularly

---

## Troubleshooting

### "Login failed"
- Check credentials
- Try manually logging in (profile reuse)
- Check if 2FA is enabled (not supported)

### "FinBERT model download failed"
- Requires internet connection on first run
- Model size: ~400 MB
- Check disk space

### "ChromeDriver version mismatch"
- Install: `pip install webdriver-manager`
- Auto-downloads correct version

### "Rate limited / IP blocked"
- Increase `rate_limit` parameter (5-10 seconds)
- Use VPN or proxy
- Wait 24 hours

### "Out of memory (LLM)"
- Reduce `max_articles` parameter
- Use `model='haiku'` for cheaper/faster LLM
- Process in batches

---

**Last Updated:** 2026-01-25
**Version:** 1.0
**Maintained by:** opus_dei/aiCode project
