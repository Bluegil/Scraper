# Financial Times Research Scraper

A sophisticated web scraping and AI analysis pipeline for financial research, specializing in emerging markets, economic crises, and systemic risk analysis.

## 🌟 Features

- **Intelligent Web Scraping**: Selenium-based scraper with anti-detection capabilities
- **Two-Tier AI Analysis**:
  - **FinBERT**: Fast, free financial sentiment analysis on all articles
  - **LLM Deep Analysis**: Claude/GPT-4 for comprehensive insights on key articles
- **Multi-Source Support**: Financial Times, Reuters, CNBC, Yahoo Finance, NewsAPI
- **Data Persistence**: JSON, CSV, and SQLite storage
- **Cost-Optimized**: ~$1-7 per research topic (vs $50-100 with LLM-only approach)
- **Production-Ready**: Rate limiting, circuit breakers, error recovery, checkpointing

## 📚 Documentation

- **[WORKFLOW_EVALUATION.md](./WORKFLOW_EVALUATION.md)** - Complete architecture and progress assessment
- **[FUNCTION_REFERENCE.md](./FUNCTION_REFERENCE.md)** - Quick function lookup and usage patterns
- **[SECURITY_UX_GUIDE.md](./SECURITY_UX_GUIDE.md)** - Security hardening and UX improvements

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
git clone git@github.com:Bluegil/Scraper.git
cd Scraper

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use any text editor
```

Required credentials:
- **FT_EMAIL** and **FT_PASSWORD** - Your Financial Times login
- **CLAUDE_API_KEY** - For deep LLM analysis (optional but recommended)

### 3. Run Your First Scrape

```bash
# Basic scraping
python finalScrape.py

# Or use the CLI (recommended)
python cli.py scrape --query "Venezuela economic crisis" --articles 50
```

## 📖 Usage Examples

### Example 1: Simple Scraping

```python
from finalScrape import FTResearchScraper, DataStorage
from config import Config

# Initialize
scraper = FTResearchScraper(headless=False)
storage = DataStorage('my_research')

# Login and scrape
scraper.login(Config.FT_EMAIL, Config.FT_PASSWORD)
dataset = scraper.collect_dataset(
    query='BRICS emerging markets',
    target_articles=50,
    rate_limit=5
)

# Save
storage.save_all(dataset, 'BRICS_research')
scraper.close()
```

### Example 2: AI Analysis

```python
from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
from config import Config
import json

# Load scraped data
with open('BRICS_research_dataset.json') as f:
    articles = json.load(f)

# Initialize analyzer
analyzer = HybridFinancialAnalyzer(
    llm_provider='anthropic',
    llm_api_key=Config.CLAUDE_API_KEY
)

# Phase 1: FinBERT on all articles (free, fast)
analyzed = analyzer.analyze_bulk(articles)

# Phase 2: LLM deep dive on 10 key articles
deep = analyzer.analyze_deep(
    analyzed,
    research_focus='Focus on systemic risk and contagion',
    max_articles=10
)

# Generate report
report = analyzer.generate_comparative_report(deep)
```

### Example 3: CLI Tool

```bash
# Interactive setup
python cli.py setup

# Scrape with analysis
python cli.py run --query "Venezuela crisis" --articles 50 --analyze

# Show configuration
python cli.py config
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     DATA COLLECTION                          │
│  finalScrape.py │ seleniumFt.py │ news_scraper.py           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    STORAGE & ADAPTER                         │
│  adapter.py │ DataStorage (JSON, CSV, SQLite)               │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      ANALYSIS                                │
│  FinBERT (free) → LLM (selective)                           │
│  llmEnhancedFinancialWebScraper.py                          │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    INTEGRATION                               │
│  integration_pipeline.py │ 4 integration methods            │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Key Modules

### Core Scraping
- **`finalScrape.py`** - Main FT scraper with deep research capabilities
- **`news_scraper.py`** - Streamlit GUI for multi-source scraping (Reuters, CNBC, Yahoo)
- **`seleniumFt.py`** - Alternative FT scraper variants

### AI Analysis
- **`llmEnhancedFinancialWebScraper.py`** - Two-tier analysis system
  - `FinBERTAnalyzer` - Financial sentiment analysis
  - `FinancialLLMAgent` - Deep LLM analysis (Claude/GPT-4)
  - `HybridFinancialAnalyzer` - Intelligent combination

### Integration
- **`integration_pipeline.py`** - 4 workflow integration methods
- **`adapter.py`** - Abstraction layer for scraper selection

### Configuration & Security
- **`config.py`** - Centralized configuration from .env
- **`security.py`** - Input validation utilities
- **`logging_config.py`** - Secure logging with sensitive data masking

## 🔐 Security Features

- ✅ Environment variable configuration (.env)
- ✅ Input validation to prevent injection attacks
- ✅ Secure logging (masks passwords, API keys)
- ✅ Rate limiting to avoid IP bans
- ✅ Circuit breakers for failing services
- ✅ No hardcoded credentials

## 📊 Research Topics

Built-in support for:
- Black swan events in financial markets
- Systemic banking crises
- BRICS emerging market successes
- Venezuela economic crisis
- South America debt crises
- Emerging market failures

## 📈 Output Files

Per research topic:
- `{topic}_dataset.json` - Complete article data
- `{topic}_dataset.csv` - Spreadsheet format
- `{topic}_report.json` - Trend analysis
- `{topic}_trends.png` - 3-panel visualization
- `research.db` - SQLite database (all topics)

## 🛠️ Development

### Project Structure

```
aiCode/
├── finalScrape.py                        # Core scraper
├── llmEnhancedFinancialWebScraper.py    # AI analysis
├── integration_pipeline.py               # Integration methods
├── news_scraper.py                       # Multi-source GUI
├── adapter.py                            # Scraper abstraction
├── config.py                             # Configuration
├── security.py                           # Security utilities
├── logging_config.py                     # Secure logging
├── cli.py                                # Command-line tool
├── .env.example                          # Config template
├── .gitignore                            # Git exclusions
├── requirements.txt                      # Python dependencies
├── README.md                             # This file
├── WORKFLOW_EVALUATION.md                # Architecture docs
├── FUNCTION_REFERENCE.md                 # Function reference
├── SECURITY_UX_GUIDE.md                  # Security guide
└── webScraping/                          # Additional scrapers
```

### Adding New Features

1. **New Data Source**: Add scraper to `news_scraper.py` or create new module
2. **New Analysis**: Extend `HybridFinancialAnalyzer` class
3. **New Integration**: Add method to `integration_pipeline.py`

### Testing

```bash
# Run basic test
python finalScrape.py --test

# Run with small dataset
python cli.py run --query "test" --articles 5
```

## 📝 Requirements

### Python Packages
```
selenium>=4.0.0
beautifulsoup4>=4.12.0
pandas>=2.0.0
requests>=2.31.0
python-dotenv>=1.0.0
transformers>=4.30.0
torch>=2.0.0
anthropic>=0.25.0
click>=8.1.0
rich>=13.0.0
tqdm>=4.65.0
```

### External Services
- Chrome/Chromium browser
- ChromeDriver (auto-installed via webdriver-manager)
- Financial Times subscription (for full article access)
- Claude API key (optional, for deep analysis)

## ⚠️ Legal & Ethical Considerations

- ✅ Respect Terms of Service
- ✅ Use only your own account credentials
- ✅ Implement rate limiting
- ✅ Check robots.txt
- ✅ Consider privacy regulations (GDPR)
- ✅ Prefer official APIs when available

This tool is for research and educational purposes. Always comply with website terms of service and applicable laws.

## 🐛 Troubleshooting

### Common Issues

**"Login failed"**
- Verify credentials in .env
- Check if 2FA is enabled (not supported)
- Try manual login first

**"ChromeDriver version mismatch"**
```bash
pip install webdriver-manager
```

**"Rate limited / IP blocked"**
- Increase `RATE_LIMIT` in .env (try 10 seconds)
- Use VPN if necessary
- Wait 24 hours before retrying

**"Out of memory (LLM)"**
- Reduce `MAX_LLM_ARTICLES` in .env
- Use `LLM_PROVIDER=openai` with smaller model
- Process in smaller batches

## 📄 License

[Add your license here]

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## 📧 Contact

[Add your contact information]

## 🙏 Acknowledgments

- ProsusAI for FinBERT model
- Anthropic for Claude API
- Selenium and BeautifulSoup communities

---

**Built with Claude Code** | [Report Issues](https://github.com/Bluegil/Scraper/issues)
