# Security & UX Hardening Guide

## Table of Contents
1. [.env Support Implementation](#env-support-implementation)
2. [Security Hardening](#security-hardening)
3. [UX Hardening](#ux-hardening)
4. [Complete Implementation Examples](#complete-implementation-examples)

---

## 🔐 .env Support Implementation

### What is .env?

A `.env` file is a simple text file that stores environment variables (secrets, configuration) separately from your code. This prevents:
- ❌ Hardcoded passwords in source code
- ❌ Accidentally committing secrets to Git
- ❌ Sharing credentials with collaborators
- ❌ Having different configs for dev/staging/prod

### How .env Works

```
Your Code               .env File              Git Repository
┌─────────────┐        ┌─────────────┐        ┌─────────────┐
│ import os   │        │ FT_EMAIL=   │        │ ✅ Code     │
│             │───────>│ your@email  │        │ ❌ .env     │
│ email =     │        │             │        │ ✅ .env.ex  │
│ os.getenv() │        │ FT_PASSWORD=│        │             │
│             │        │ secret123   │        │             │
└─────────────┘        └─────────────┘        └─────────────┘
```

### Step 1: Install python-dotenv

```bash
pip install python-dotenv
```

### Step 2: Create .env File

Create `/Users/boss1/vDir2/opus_dei/aiCode/.env`:

```bash
# Financial Times Credentials
FT_EMAIL=your_email@example.com
FT_PASSWORD=your_secure_password

# API Keys
CLAUDE_API_KEY=sk-ant-api03-xxxxx
OPENAI_API_KEY=sk-xxxxx
NEWSAPI_KEY=xxxxx

# Database Configuration
DB_PATH=./financial_crisis_research/research.db
DATA_DIR=./financial_crisis_research

# Scraping Configuration
HEADLESS=false
USE_PROFILE=true
RATE_LIMIT=5
MAX_ARTICLES_PER_TOPIC=50

# Analysis Configuration
LLM_PROVIDER=anthropic
MAX_LLM_ARTICLES=10
ENABLE_FINBERT=true
ENABLE_LLM_ANALYSIS=true
```

### Step 3: Create .env.example Template

Create `/Users/boss1/vDir2/opus_dei/aiCode/.env.example`:

```bash
# Copy this file to .env and fill in your actual values
# Never commit .env to Git!

# Financial Times Credentials
FT_EMAIL=your_email@example.com
FT_PASSWORD=your_password_here

# API Keys
CLAUDE_API_KEY=sk-ant-api03-your-key-here
OPENAI_API_KEY=sk-your-key-here
NEWSAPI_KEY=your-key-here

# Database Configuration
DB_PATH=./financial_crisis_research/research.db
DATA_DIR=./financial_crisis_research

# Scraping Configuration (true/false)
HEADLESS=false
USE_PROFILE=true
RATE_LIMIT=5
MAX_ARTICLES_PER_TOPIC=50

# Analysis Configuration
LLM_PROVIDER=anthropic  # or 'openai'
MAX_LLM_ARTICLES=10
ENABLE_FINBERT=true
ENABLE_LLM_ANALYSIS=true
```

### Step 4: Update .gitignore

Create or update `/Users/boss1/vDir2/opus_dei/aiCode/.gitignore`:

```bash
# Environment variables
.env
.env.local
.env.*.local

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
ENV/

# Data files (optional - if datasets are large)
*.db
*.sqlite
financial_crisis_research/
llm_analysis_output/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Temporary files
temp/
tmp/
*.tmp
```

### Step 5: Create Config Module

Create `/Users/boss1/vDir2/opus_dei/aiCode/config.py`:

```python
"""
Configuration management using environment variables
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Application configuration"""

    # Financial Times Credentials
    FT_EMAIL = os.getenv('FT_EMAIL')
    FT_PASSWORD = os.getenv('FT_PASSWORD')

    # API Keys
    CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    NEWSAPI_KEY = os.getenv('NEWSAPI_KEY')

    # Database Configuration
    DB_PATH = os.getenv('DB_PATH', './financial_crisis_research/research.db')
    DATA_DIR = os.getenv('DATA_DIR', './financial_crisis_research')

    # Scraping Configuration
    HEADLESS = os.getenv('HEADLESS', 'false').lower() == 'true'
    USE_PROFILE = os.getenv('USE_PROFILE', 'true').lower() == 'true'
    RATE_LIMIT = int(os.getenv('RATE_LIMIT', '5'))
    MAX_ARTICLES_PER_TOPIC = int(os.getenv('MAX_ARTICLES_PER_TOPIC', '50'))

    # Analysis Configuration
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'anthropic')
    MAX_LLM_ARTICLES = int(os.getenv('MAX_LLM_ARTICLES', '10'))
    ENABLE_FINBERT = os.getenv('ENABLE_FINBERT', 'true').lower() == 'true'
    ENABLE_LLM_ANALYSIS = os.getenv('ENABLE_LLM_ANALYSIS', 'false').lower() == 'true'

    @classmethod
    def validate(cls):
        """Validate required configuration"""
        errors = []

        # Check required credentials
        if not cls.FT_EMAIL:
            errors.append("FT_EMAIL not set in .env")
        if not cls.FT_PASSWORD:
            errors.append("FT_PASSWORD not set in .env")

        # Check API keys if LLM is enabled
        if cls.ENABLE_LLM_ANALYSIS:
            if cls.LLM_PROVIDER == 'anthropic' and not cls.CLAUDE_API_KEY:
                errors.append("CLAUDE_API_KEY not set in .env (required when LLM_PROVIDER=anthropic)")
            elif cls.LLM_PROVIDER == 'openai' and not cls.OPENAI_API_KEY:
                errors.append("OPENAI_API_KEY not set in .env (required when LLM_PROVIDER=openai)")

        if errors:
            raise ValueError("Configuration errors:\n  - " + "\n  - ".join(errors))

        return True

    @classmethod
    def display(cls):
        """Display current configuration (hiding secrets)"""
        print("="*60)
        print("CURRENT CONFIGURATION")
        print("="*60)
        print(f"FT Email: {cls._mask(cls.FT_EMAIL)}")
        print(f"FT Password: {cls._mask(cls.FT_PASSWORD)}")
        print(f"Claude API Key: {cls._mask(cls.CLAUDE_API_KEY)}")
        print(f"OpenAI API Key: {cls._mask(cls.OPENAI_API_KEY)}")
        print(f"NewsAPI Key: {cls._mask(cls.NEWSAPI_KEY)}")
        print(f"\nData Directory: {cls.DATA_DIR}")
        print(f"Database Path: {cls.DB_PATH}")
        print(f"\nHeadless Mode: {cls.HEADLESS}")
        print(f"Use Profile: {cls.USE_PROFILE}")
        print(f"Rate Limit: {cls.RATE_LIMIT}s")
        print(f"Max Articles/Topic: {cls.MAX_ARTICLES_PER_TOPIC}")
        print(f"\nLLM Provider: {cls.LLM_PROVIDER}")
        print(f"Max LLM Articles: {cls.MAX_LLM_ARTICLES}")
        print(f"Enable FinBERT: {cls.ENABLE_FINBERT}")
        print(f"Enable LLM Analysis: {cls.ENABLE_LLM_ANALYSIS}")
        print("="*60)

    @staticmethod
    def _mask(value):
        """Mask sensitive values"""
        if not value:
            return "❌ NOT SET"
        if len(value) <= 8:
            return "***"
        return value[:4] + "***" + value[-4:]


# Validate on import
try:
    Config.validate()
    print("✅ Configuration loaded successfully")
except ValueError as e:
    print(f"⚠️ Configuration warning: {e}")
    print("\n💡 Please check your .env file")
```

### Step 6: Update Your Scripts

**Before (finalScrape.py):**
```python
# BAD - Hardcoded credentials
def research_financial_crises():
    scraper = FTResearchScraper()
    email = input("Enter FT email: ")  # Manual input
    password = input("Enter FT password: ")
    scraper.login(email, password)
```

**After (finalScrape.py):**
```python
# GOOD - Using config
from config import Config

def research_financial_crises():
    # Validate config first
    try:
        Config.validate()
    except ValueError as e:
        print(f"❌ {e}")
        return

    scraper = FTResearchScraper(
        headless=Config.HEADLESS,
        use_profile=Config.USE_PROFILE
    )

    # Use credentials from .env
    if scraper.login(Config.FT_EMAIL, Config.FT_PASSWORD):
        dataset = scraper.collect_dataset(
            query='Venezuela crisis',
            target_articles=Config.MAX_ARTICLES_PER_TOPIC,
            rate_limit=Config.RATE_LIMIT
        )
```

---

## 🔒 Security Hardening

### 1. Input Validation

**Problem:** SQL injection, command injection, XSS attacks

**Solution:**
```python
import re
from urllib.parse import quote

class SecurityValidator:
    """Input validation utilities"""

    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValueError(f"Invalid email format: {email}")
        return email

    @staticmethod
    def validate_query(query):
        """Validate search query"""
        # Remove potentially dangerous characters
        if not query or len(query.strip()) == 0:
            raise ValueError("Query cannot be empty")

        # Limit length
        if len(query) > 200:
            raise ValueError("Query too long (max 200 characters)")

        # URL-encode for safety
        return quote(query)

    @staticmethod
    def validate_filename(filename):
        """Validate filename to prevent path traversal"""
        # Remove path components
        filename = os.path.basename(filename)

        # Remove dangerous characters
        filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', filename)

        # Prevent hidden files
        if filename.startswith('.'):
            filename = '_' + filename

        return filename

    @staticmethod
    def validate_url(url):
        """Validate URL is from allowed domains"""
        allowed_domains = [
            'ft.com',
            'www.ft.com',
            'reuters.com',
            'www.reuters.com'
        ]

        from urllib.parse import urlparse
        parsed = urlparse(url)

        if parsed.netloc not in allowed_domains:
            raise ValueError(f"URL domain not allowed: {parsed.netloc}")

        return url
```

**Usage:**
```python
from security import SecurityValidator

# Validate user input
email = SecurityValidator.validate_email(user_input_email)
query = SecurityValidator.validate_query(user_input_query)
url = SecurityValidator.validate_url(article_url)
```

### 2. Secure Credential Storage

**Problem:** Plain text passwords, exposed API keys

**Solution:**
```python
import keyring
from cryptography.fernet import Fernet

class SecureCredentials:
    """Secure credential storage using system keyring"""

    SERVICE_NAME = 'ft_scraper'

    @classmethod
    def store_credential(cls, key, value):
        """Store credential in system keyring"""
        keyring.set_password(cls.SERVICE_NAME, key, value)

    @classmethod
    def get_credential(cls, key):
        """Retrieve credential from system keyring"""
        return keyring.get_password(cls.SERVICE_NAME, key)

    @classmethod
    def delete_credential(cls, key):
        """Delete credential from system keyring"""
        try:
            keyring.delete_password(cls.SERVICE_NAME, key)
        except keyring.errors.PasswordDeleteError:
            pass

    @classmethod
    def setup_credentials(cls):
        """Interactive credential setup"""
        import getpass

        print("🔐 Secure Credential Setup")
        print("Credentials will be stored in your system keyring\n")

        email = input("FT Email: ")
        password = getpass.getpass("FT Password: ")

        cls.store_credential('FT_EMAIL', email)
        cls.store_credential('FT_PASSWORD', password)

        print("✅ Credentials stored securely")
```

**Installation:**
```bash
pip install keyring cryptography
```

**Usage:**
```python
# First time setup
SecureCredentials.setup_credentials()

# Later use
email = SecureCredentials.get_credential('FT_EMAIL')
password = SecureCredentials.get_credential('FT_PASSWORD')
```

### 3. Error Handling & Logging

**Problem:** Exposed error messages leak information

**Solution:**
```python
import logging
from logging.handlers import RotatingFileHandler
import traceback

class SecureLogger:
    """Secure logging with sensitive data filtering"""

    def __init__(self, name='ft_scraper'):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)

        # File handler (detailed logs)
        file_handler = RotatingFileHandler(
            'logs/scraper.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)

        # Console handler (user-friendly)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(levelname)s: %(message)s'
        )
        console_handler.setFormatter(console_formatter)

        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def _sanitize_message(self, message):
        """Remove sensitive data from log messages"""
        import re

        # Mask email addresses
        message = re.sub(
            r'([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'\1***@\2',
            message
        )

        # Mask API keys
        message = re.sub(
            r'(sk-[a-zA-Z0-9]{8})[a-zA-Z0-9]+',
            r'\1***',
            message
        )

        # Mask passwords (common patterns)
        message = re.sub(
            r'password["\']?\s*[:=]\s*["\']?([^\s"\']+)',
            r'password=***',
            message,
            flags=re.IGNORECASE
        )

        return message

    def info(self, message):
        self.logger.info(self._sanitize_message(str(message)))

    def error(self, message, exc_info=None):
        sanitized = self._sanitize_message(str(message))
        if exc_info:
            self.logger.error(sanitized, exc_info=exc_info)
        else:
            self.logger.error(sanitized)

    def warning(self, message):
        self.logger.warning(self._sanitize_message(str(message)))

    def debug(self, message):
        self.logger.debug(self._sanitize_message(str(message)))

# Global logger
logger = SecureLogger()
```

**Usage:**
```python
from logging_config import logger

try:
    scraper.login(email, password)
    logger.info(f"Login successful for {email}")  # Logs: "Login successful for user***@example.com"
except Exception as e:
    logger.error(f"Login failed: {e}", exc_info=True)
    raise
```

### 4. Rate Limiting & Circuit Breaker

**Problem:** IP bans, server overload

**Solution:**
```python
import time
from datetime import datetime, timedelta
from collections import deque

class RateLimiter:
    """Rate limiting with exponential backoff"""

    def __init__(self, max_requests=60, time_window=60):
        """
        Args:
            max_requests: Maximum requests in time window
            time_window: Time window in seconds
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()

    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = datetime.now()

        # Remove old requests outside time window
        cutoff = now - timedelta(seconds=self.time_window)
        while self.requests and self.requests[0] < cutoff:
            self.requests.popleft()

        # Check if we're at limit
        if len(self.requests) >= self.max_requests:
            # Calculate wait time
            oldest = self.requests[0]
            wait_until = oldest + timedelta(seconds=self.time_window)
            wait_seconds = (wait_until - now).total_seconds()

            if wait_seconds > 0:
                print(f"⏳ Rate limit reached, waiting {wait_seconds:.1f}s...")
                time.sleep(wait_seconds)

        # Record this request
        self.requests.append(now)


class CircuitBreaker:
    """Circuit breaker for failing services"""

    def __init__(self, failure_threshold=5, timeout=60):
        """
        Args:
            failure_threshold: Failures before opening circuit
            timeout: Seconds before attempting reset
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.last_failure = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN

    def call(self, func, *args, **kwargs):
        """Execute function with circuit breaker"""
        if self.state == 'OPEN':
            # Check if timeout expired
            if datetime.now() - self.last_failure > timedelta(seconds=self.timeout):
                self.state = 'HALF_OPEN'
                print("🔄 Circuit breaker: Attempting reset")
            else:
                raise Exception("Circuit breaker OPEN - service unavailable")

        try:
            result = func(*args, **kwargs)

            # Success - reset if we were recovering
            if self.state == 'HALF_OPEN':
                self.state = 'CLOSED'
                self.failures = 0
                print("✅ Circuit breaker: Reset successful")

            return result

        except Exception as e:
            self.failures += 1
            self.last_failure = datetime.now()

            if self.failures >= self.failure_threshold:
                self.state = 'OPEN'
                print(f"⚠️ Circuit breaker OPEN after {self.failures} failures")

            raise


# Usage
rate_limiter = RateLimiter(max_requests=30, time_window=60)
circuit_breaker = CircuitBreaker(failure_threshold=5, timeout=300)

def scrape_with_protection(url):
    rate_limiter.wait_if_needed()
    return circuit_breaker.call(scraper.scrape_article, url)
```

### 5. Secure Session Management

**Problem:** Session hijacking, cookie theft

**Solution:**
```python
import hashlib
import secrets
from datetime import datetime, timedelta

class SecureSession:
    """Secure session management for scraper"""

    def __init__(self, scraper):
        self.scraper = scraper
        self.session_id = None
        self.created_at = None
        self.expires_at = None
        self.session_max_age = timedelta(hours=2)

    def create_session(self, email, password):
        """Create new authenticated session"""
        # Generate secure session ID
        self.session_id = secrets.token_urlsafe(32)
        self.created_at = datetime.now()
        self.expires_at = self.created_at + self.session_max_age

        # Login
        success = self.scraper.login(email, password)

        if not success:
            self.session_id = None
            raise Exception("Authentication failed")

        logger.info(f"Session created: {self.session_id[:8]}***")
        return self.session_id

    def is_valid(self):
        """Check if session is still valid"""
        if not self.session_id:
            return False

        if datetime.now() > self.expires_at:
            logger.warning("Session expired")
            return False

        return True

    def renew_if_needed(self):
        """Renew session if close to expiry"""
        if not self.is_valid():
            raise Exception("Session invalid - please re-authenticate")

        time_remaining = self.expires_at - datetime.now()

        # Renew if less than 30 minutes remaining
        if time_remaining < timedelta(minutes=30):
            logger.info("Renewing session")
            self.expires_at = datetime.now() + self.session_max_age

    def destroy(self):
        """Destroy session"""
        self.session_id = None
        self.created_at = None
        self.expires_at = None
        logger.info("Session destroyed")
```

---

## 🎨 UX Hardening

### 1. Progress Indicators

**Problem:** Users don't know what's happening

**Solution:**
```python
from tqdm import tqdm
import sys

class ProgressTracker:
    """User-friendly progress tracking"""

    def __init__(self, total, desc="Processing"):
        self.pbar = tqdm(
            total=total,
            desc=desc,
            unit="article",
            bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]'
        )
        self.start_time = time.time()

    def update(self, n=1, status=""):
        """Update progress"""
        self.pbar.update(n)
        if status:
            self.pbar.set_postfix_str(status)

    def close(self):
        """Close progress bar"""
        elapsed = time.time() - self.start_time
        self.pbar.close()
        print(f"✅ Completed in {elapsed:.1f}s")

# Usage
tracker = ProgressTracker(total=50, desc="Scraping articles")
for i, url in enumerate(urls):
    article = scraper.scrape_article(url)
    tracker.update(status=f"Latest: {article['title'][:30]}...")
tracker.close()
```

### 2. Interactive CLI

**Problem:** Complex workflows are hard to use

**Solution:**
```python
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

@click.group()
def cli():
    """Financial Times Research Scraper"""
    pass

@cli.command()
@click.option('--query', '-q', prompt='Research topic', help='Search query')
@click.option('--articles', '-n', default=50, help='Number of articles')
@click.option('--headless/--no-headless', default=False, help='Run browser in headless mode')
@click.option('--analyze/--no-analyze', default=False, help='Run AI analysis after scraping')
def scrape(query, articles, headless, analyze):
    """Scrape articles from Financial Times"""

    console.print(Panel.fit(
        f"[bold blue]Starting scrape[/bold blue]\n"
        f"Query: {query}\n"
        f"Articles: {articles}\n"
        f"Headless: {headless}\n"
        f"Analyze: {analyze}",
        title="Configuration"
    ))

    # Load config
    from config import Config

    # Create scraper
    with console.status("[bold green]Initializing browser...") as status:
        scraper = FTResearchScraper(headless=headless)
        status.update("[bold green]Logging in...")
        scraper.login(Config.FT_EMAIL, Config.FT_PASSWORD)

    # Scrape
    console.print("\n[bold yellow]Scraping articles...[/bold yellow]")
    dataset = scraper.collect_dataset(query, articles)

    # Save
    storage = DataStorage()
    storage.save_all(dataset, query)

    console.print(f"\n[bold green]✅ Saved {len(dataset)} articles[/bold green]")

    # Optional analysis
    if analyze:
        console.print("\n[bold yellow]Running analysis...[/bold yellow]")
        # ... run analysis

    scraper.close()

@cli.command()
@click.argument('file_path')
@click.option('--llm/--no-llm', default=False, help='Enable LLM analysis')
@click.option('--max-llm', default=10, help='Max articles for LLM')
def analyze(file_path, llm, max_llm):
    """Analyze scraped articles"""

    import json

    console.print(f"[bold blue]Loading {file_path}...[/bold blue]")

    with open(file_path) as f:
        articles = json.load(f)

    console.print(f"Loaded {len(articles)} articles\n")

    from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
    from config import Config

    # Initialize analyzer
    if llm:
        analyzer = HybridFinancialAnalyzer(
            llm_provider=Config.LLM_PROVIDER,
            llm_api_key=Config.CLAUDE_API_KEY
        )
    else:
        analyzer = HybridFinancialAnalyzer()

    # FinBERT analysis
    with console.status("[bold green]Running FinBERT analysis..."):
        results = analyzer.analyze_bulk(articles)

    console.print("[bold green]✅ FinBERT complete[/bold green]")

    # LLM analysis
    if llm:
        console.print(f"\n[bold yellow]Running LLM analysis on {max_llm} articles...[/bold yellow]")
        deep = analyzer.analyze_deep(results, max_articles=max_llm)
        analyzer.generate_comparative_report(deep)

    console.print("\n[bold green]✅ Analysis complete[/bold green]")

@cli.command()
def config():
    """Show current configuration"""
    from config import Config

    table = Table(title="Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("FT Email", Config._mask(Config.FT_EMAIL))
    table.add_row("FT Password", Config._mask(Config.FT_PASSWORD))
    table.add_row("Claude API Key", Config._mask(Config.CLAUDE_API_KEY))
    table.add_row("Data Directory", Config.DATA_DIR)
    table.add_row("Rate Limit", f"{Config.RATE_LIMIT}s")
    table.add_row("Max Articles/Topic", str(Config.MAX_ARTICLES_PER_TOPIC))

    console.print(table)

@cli.command()
def setup():
    """Interactive setup wizard"""
    console.print(Panel.fit(
        "[bold blue]Financial Times Scraper Setup[/bold blue]\n"
        "This wizard will help you configure the scraper",
        title="Setup Wizard"
    ))

    # Check if .env exists
    import os
    if os.path.exists('.env'):
        if not click.confirm('\n.env file already exists. Overwrite?'):
            return

    # Collect information
    console.print("\n[bold yellow]Credentials[/bold yellow]")
    ft_email = click.prompt('FT Email')
    ft_password = click.prompt('FT Password', hide_input=True)

    console.print("\n[bold yellow]API Keys (optional)[/bold yellow]")
    claude_key = click.prompt('Claude API Key (or press Enter to skip)', default='', show_default=False)

    console.print("\n[bold yellow]Configuration[/bold yellow]")
    headless = click.confirm('Run browser in headless mode?', default=False)
    rate_limit = click.prompt('Rate limit (seconds between requests)', default=5, type=int)

    # Write .env file
    env_content = f"""# Generated by setup wizard
FT_EMAIL={ft_email}
FT_PASSWORD={ft_password}
CLAUDE_API_KEY={claude_key}
OPENAI_API_KEY=
NEWSAPI_KEY=

DB_PATH=./financial_crisis_research/research.db
DATA_DIR=./financial_crisis_research

HEADLESS={str(headless).lower()}
USE_PROFILE=true
RATE_LIMIT={rate_limit}
MAX_ARTICLES_PER_TOPIC=50

LLM_PROVIDER=anthropic
MAX_LLM_ARTICLES=10
ENABLE_FINBERT=true
ENABLE_LLM_ANALYSIS={'true' if claude_key else 'false'}
"""

    with open('.env', 'w') as f:
        f.write(env_content)

    console.print("\n[bold green]✅ Configuration saved to .env[/bold green]")
    console.print("\n[italic]You can now run: python cli.py scrape[/italic]")

if __name__ == '__main__':
    cli()
```

**Installation:**
```bash
pip install click rich tqdm
```

**Usage:**
```bash
# Interactive setup
python cli.py setup

# Scrape with analysis
python cli.py scrape --query "Venezuela crisis" --articles 50 --analyze

# Analyze existing file
python cli.py analyze my_dataset.json --llm --max-llm 15

# Show config
python cli.py config
```

### 3. Error Recovery

**Problem:** Crashes lose all progress

**Solution:**
```python
import json
import os
from pathlib import Path

class CheckpointManager:
    """Save progress to recover from crashes"""

    def __init__(self, checkpoint_file='checkpoint.json'):
        self.checkpoint_file = checkpoint_file
        self.checkpoint = self.load()

    def load(self):
        """Load existing checkpoint"""
        if os.path.exists(self.checkpoint_file):
            with open(self.checkpoint_file) as f:
                return json.load(f)
        return {
            'completed_urls': [],
            'completed_articles': [],
            'current_query': None,
            'total_target': 0
        }

    def save(self):
        """Save checkpoint"""
        with open(self.checkpoint_file, 'w') as f:
            json.dump(self.checkpoint, f, indent=2)

    def start_query(self, query, target):
        """Start new query"""
        self.checkpoint['current_query'] = query
        self.checkpoint['total_target'] = target
        self.checkpoint['completed_urls'] = []
        self.checkpoint['completed_articles'] = []
        self.save()

    def add_article(self, article):
        """Record completed article"""
        self.checkpoint['completed_urls'].append(article['url'])
        self.checkpoint['completed_articles'].append(article)
        self.save()

    def is_completed(self, url):
        """Check if URL already processed"""
        return url in self.checkpoint['completed_urls']

    def get_progress(self):
        """Get current progress"""
        completed = len(self.checkpoint['completed_articles'])
        total = self.checkpoint['total_target']
        return completed, total

    def clear(self):
        """Clear checkpoint"""
        self.checkpoint = {
            'completed_urls': [],
            'completed_articles': [],
            'current_query': None,
            'total_target': 0
        }
        self.save()

# Usage
checkpoint = CheckpointManager()

# Check if resuming
if checkpoint.checkpoint['current_query']:
    print(f"📋 Resuming query: {checkpoint.checkpoint['current_query']}")
    completed, total = checkpoint.get_progress()
    print(f"   Progress: {completed}/{total}")

checkpoint.start_query('Venezuela crisis', 50)

for url in urls:
    if checkpoint.is_completed(url):
        print(f"⏭️  Skipping {url} (already completed)")
        continue

    try:
        article = scraper.scrape_article(url)
        checkpoint.add_article(article)
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted - progress saved!")
        print("   Run again to resume")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Failed {url}: {e}")
        continue

# Success - clear checkpoint
checkpoint.clear()
```

---

## 📦 Complete Implementation Examples

### Example 1: Secure Scraper

Create `/Users/boss1/vDir2/opus_dei/aiCode/secure_scraper.py`:

```python
"""
Secure version of finalScrape.py with all hardening applied
"""
from config import Config
from security import SecurityValidator
from logging_config import logger
from progress import ProgressTracker, CheckpointManager
from rate_limiting import RateLimiter, CircuitBreaker
from finalScrape import FTResearchScraper, DataStorage

def secure_research_workflow(query, target_articles=50):
    """
    Secure research workflow with all protections
    """

    # Validate inputs
    try:
        query = SecurityValidator.validate_query(query)
        Config.validate()
    except ValueError as e:
        logger.error(f"Validation failed: {e}")
        return None

    # Initialize components
    checkpoint = CheckpointManager(f'checkpoint_{query}.json')
    rate_limiter = RateLimiter(max_requests=30, time_window=60)
    circuit_breaker = CircuitBreaker(failure_threshold=5, timeout=300)
    storage = DataStorage(Config.DATA_DIR)

    # Check for resume
    if checkpoint.checkpoint['current_query'] == query:
        completed, total = checkpoint.get_progress()
        logger.info(f"Resuming: {completed}/{total} completed")
    else:
        checkpoint.start_query(query, target_articles)

    # Initialize scraper
    scraper = FTResearchScraper(
        headless=Config.HEADLESS,
        use_profile=Config.USE_PROFILE
    )

    try:
        # Login
        logger.info("Authenticating...")
        if not scraper.login(Config.FT_EMAIL, Config.FT_PASSWORD):
            raise Exception("Authentication failed")

        # Search articles
        logger.info(f"Searching for: {query}")
        article_list = scraper.search_articles_deep(query, target_articles)

        # Scrape with progress tracking
        tracker = ProgressTracker(len(article_list), desc="Scraping")
        dataset = []

        for meta in article_list:
            url = meta['url']

            # Skip if already done
            if checkpoint.is_completed(url):
                tracker.update(status="Skipped (cached)")
                continue

            # Rate limiting
            rate_limiter.wait_if_needed()

            # Scrape with circuit breaker
            try:
                article = circuit_breaker.call(
                    scraper.scrape_article,
                    url
                )

                if article:
                    article['search_query'] = query
                    dataset.append(article)
                    checkpoint.add_article(article)
                    tracker.update(status=f"{article['title'][:30]}...")
                else:
                    tracker.update(status="Failed")

            except Exception as e:
                logger.error(f"Scrape failed for {url}: {e}")
                tracker.update(status="Error")

        tracker.close()

        # Save
        logger.info("Saving dataset...")
        storage.save_all(dataset, query)

        # Clear checkpoint on success
        checkpoint.clear()

        logger.info(f"✅ Complete: {len(dataset)} articles saved")
        return dataset

    except KeyboardInterrupt:
        logger.warning("Interrupted - progress saved")
        return None
    except Exception as e:
        logger.error(f"Workflow failed: {e}", exc_info=True)
        return None
    finally:
        scraper.close()


if __name__ == "__main__":
    # Show config
    Config.display()

    # Run secure workflow
    dataset = secure_research_workflow(
        query='Venezuela economic crisis',
        target_articles=50
    )
```

### Example 2: CLI Tool

Create `/Users/boss1/vDir2/opus_dei/aiCode/cli.py`:

```python
"""
Command-line interface for the scraper
"""
import click
from rich.console import Console
from secure_scraper import secure_research_workflow
from config import Config

console = Console()

@click.group()
def cli():
    """Financial Times Research Scraper CLI"""
    pass

@cli.command()
@click.option('--query', '-q', required=True, help='Search query')
@click.option('--articles', '-n', default=50, help='Number of articles')
@click.option('--analyze/--no-analyze', default=False, help='Run AI analysis')
def run(query, articles, analyze):
    """Run complete research workflow"""

    console.print(f"[bold blue]Query:[/bold blue] {query}")
    console.print(f"[bold blue]Articles:[/bold blue] {articles}\n")

    # Scrape
    dataset = secure_research_workflow(query, articles)

    if not dataset:
        console.print("[bold red]❌ Scraping failed[/bold red]")
        return

    # Optional analysis
    if analyze:
        console.print("\n[bold yellow]Running analysis...[/bold yellow]")
        from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer

        analyzer = HybridFinancialAnalyzer(
            llm_provider=Config.LLM_PROVIDER,
            llm_api_key=Config.CLAUDE_API_KEY if Config.ENABLE_LLM_ANALYSIS else None
        )

        results = analyzer.analyze_bulk(dataset)

        if Config.ENABLE_LLM_ANALYSIS:
            deep = analyzer.analyze_deep(results, max_articles=Config.MAX_LLM_ARTICLES)
            analyzer.generate_comparative_report(deep)

    console.print("\n[bold green]✅ Complete![/bold green]")

if __name__ == '__main__':
    cli()
```

---

## 🚀 Quick Start Guide

### 1. First Time Setup

```bash
# 1. Install dependencies
pip install python-dotenv click rich tqdm keyring cryptography

# 2. Run setup wizard
python cli.py setup

# 3. Verify configuration
python cli.py config
```

### 2. Daily Usage

```bash
# Simple scrape
python cli.py run --query "Venezuela crisis" --articles 50

# Scrape with analysis
python cli.py run --query "BRICS" --articles 30 --analyze

# Resume interrupted scrape (automatic)
python cli.py run --query "Venezuela crisis" --articles 50
```

### 3. Monitoring

```bash
# Check logs
tail -f logs/scraper.log

# Check progress
ls checkpoint_*.json
```

---

## ✅ Security Checklist

Before going to production, ensure:

- [ ] `.env` file created and populated
- [ ] `.env` added to `.gitignore`
- [ ] `.env.example` committed to Git
- [ ] No hardcoded credentials in code
- [ ] Input validation on all user inputs
- [ ] Rate limiting enabled
- [ ] Circuit breaker configured
- [ ] Logging configured (with sensitive data masking)
- [ ] Error handling on all network calls
- [ ] Checkpoint/resume functionality working
- [ ] Progress indicators for long operations
- [ ] CLI help documentation complete
- [ ] Dependencies pinned in requirements.txt

---

**Last Updated:** 2026-01-25
**Version:** 1.0
