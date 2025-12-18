"""
FT Financial Crisis & Emerging Markets Trend Analyzer
======================================================

Research Topics:
- Black swan events
- Systemic crises
- Emerging market successes (BRICS)
- Emerging market failures (Venezuela, South America)

Features:
- Deep web scraping (50-100+ articles per topic)
- Sentiment analysis over time
- Theme extraction
- Automated file storage (JSON, CSV, SQLite)

Installation:
pip install selenium beautifulsoup4 pandas matplotlib seaborn textblob undetected-chromedriver
"""

import time
import json
import re
import sqlite3
from datetime import datetime, timedelta
from collections import Counter
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup

# Analysis libraries
try:
    from textblob import TextBlob
    import matplotlib.pyplot as plt
    import seaborn as sns
    HAS_ANALYSIS = True
except ImportError:
    print("⚠️ Install: pip install textblob matplotlib seaborn")
    HAS_ANALYSIS = False

# Browser automation
try:
    import undetected_chromedriver as uc
    HAS_UC = True
except ImportError:
    from selenium import webdriver
    HAS_UC = False


# ============================================
# ENHANCED SCRAPER
# ============================================

class FTResearchScraper:
    """
    FT scraper for financial crisis and emerging markets research
    """
    
    def __init__(self, headless=False, use_profile=True):
        print("🚀 Initializing FT Research Scraper...")
        
        if HAS_UC:
            options = uc.ChromeOptions()
        else:
            from selenium.webdriver.chrome.options import Options
            options = Options()
        
        # Basic options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        if use_profile:
            import os
            profile_dir = os.path.expanduser('~/.ft_scraper_profile')
            options.add_argument(f'--user-data-dir={profile_dir}')
        
        if headless:
            options.add_argument('--headless=new')
        
        # Try different drivers
        try:
            if HAS_UC:
                self.driver = uc.Chrome(
                    options=options, 
                    version_main=None,
                    use_subprocess=False
                )
                print("✅ Using undetected-chromedriver")
            else:
                raise ImportError("Fallback")
        except:
            try:
                from selenium import webdriver
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                print("✅ Using standard ChromeDriver")
            except:
                from selenium import webdriver
                self.driver = webdriver.Chrome(options=options)
                print("✅ Using system ChromeDriver")
        
        self.driver.set_page_load_timeout(30)
        self.driver.implicitly_wait(5)
        print("✅ Browser initialized")
    
    def smart_wait(self, min_sec=2, max_sec=5):
        import random
        time.sleep(random.uniform(min_sec, max_sec))
    
    def accept_cookies(self):
        try:
            button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept')]"))
            )
            button.click()
            self.smart_wait(1, 2)
        except:
            pass
    
    def login(self, email, password):
        print("🔐 Logging in...")
        self.driver.get("https://www.ft.com")
        self.smart_wait(2, 3)
        self.accept_cookies()
        
        try:
            sign_in = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "Sign In"))
            )
            sign_in.click()
            self.smart_wait(2, 3)
        except:
            self.driver.get("https://accounts.ft.com/login")
            self.smart_wait(2, 3)
        
        self.accept_cookies()
        
        try:
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "enter-email"))
            )
            email_input.send_keys(email)
            continue_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            continue_btn.click()
            self.smart_wait(2, 3)
        except Exception as e:
            print(f"⚠️ Email: {e}")
        
        try:
            password_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "enter-password"))
            )
            password_input.send_keys(password)
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            submit_btn.click()
            self.smart_wait(4, 6)
        except Exception as e:
            print(f"⚠️ Password: {e}")
        
        if "myft" in self.driver.current_url.lower():
            print("✅ Login successful")
            return True
        print("⚠️ Login uncertain")
        return False
    
    def search_articles_deep(self, query, target_articles=100):
        print(f"\n🔍 Deep search: '{query}'")
        print(f"Target: {target_articles} articles")
        
        all_articles = []
        page = 1
        
        while len(all_articles) < target_articles and page <= 10:
            print(f"\n📄 Page {page}...")
            
            search_url = f"https://www.ft.com/search?q={query.replace(' ', '+')}&page={page}"
            self.driver.get(search_url)
            self.smart_wait(3, 5)
            self.accept_cookies()
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            selectors = [
                'a.js-teaser-heading-link',
                'a[data-trackable="heading-link"]',
                'div.o-teaser__heading a',
            ]
            
            found_links = []
            for selector in selectors:
                found_links = soup.select(selector)
                if found_links:
                    break
            
            page_articles = 0
            for link in found_links:
                href = link.get('href')
                if href and '/content/' in href:
                    if not href.startswith('http'):
                        href = f"https://www.ft.com{href}"
                    
                    if href not in [a['url'] for a in all_articles]:
                        title = link.get_text(strip=True)
                        
                        date = None
                        parent = link.find_parent('div', class_='o-teaser')
                        if parent:
                            date_elem = parent.find('time')
                            if date_elem:
                                date = date_elem.get('datetime', date_elem.get_text(strip=True))
                        
                        all_articles.append({
                            'url': href,
                            'title': title,
                            'date': date,
                            'query': query
                        })
                        page_articles += 1
            
            print(f"   Found {page_articles} | Total: {len(all_articles)}/{target_articles}")
            
            if page_articles == 0:
                print("   No more articles")
                break
            
            if len(all_articles) >= target_articles:
                break
            
            page += 1
            self.smart_wait(5, 8)
        
        print(f"\n✅ Collected {len(all_articles)} URLs")
        return all_articles[:target_articles]
    
    def scrape_article(self, url):
        try:
            self.driver.get(url)
            self.smart_wait(2, 3)
            self.accept_cookies()
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            data = {
                'url': url,
                'title': None,
                'author': None,
                'date': None,
                'summary': None,
                'content': None,
                'topics': [],
                'word_count': 0
            }
            
            title = soup.find('h1', class_='o-topper__headline') or soup.find('h1')
            if title:
                data['title'] = title.get_text(strip=True)
            
            author = soup.find('a', class_='o-topper__author')
            if author:
                data['author'] = author.get_text(strip=True)
            
            date = soup.find('time')
            if date:
                data['date'] = date.get('datetime') or date.get_text(strip=True)
            
            summary = soup.find('p', class_='o-topper__standfirst')
            if summary:
                data['summary'] = summary.get_text(strip=True)
            
            article_body = soup.find('div', class_='article__content-body') or soup.find('article')
            
            if article_body:
                paragraphs = article_body.find_all('p')
                content_parts = []
                
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if len(text) > 30:
                        content_parts.append(text)
                
                data['content'] = '\n\n'.join(content_parts)
                data['word_count'] = len(data['content'].split())
            
            topics = soup.find_all('a', class_='o-topper__topic')
            data['topics'] = [t.get_text(strip=True) for t in topics]
            
            return data
            
        except Exception as e:
            print(f"   ⚠️ Error: {str(e)[:50]}")
            return None
    
    def collect_dataset(self, query, target_articles=50, rate_limit=3):
        print(f"\n{'='*60}")
        print(f"📊 COLLECTING DATASET")
        print(f"Query: {query}")
        print(f"Target: {target_articles} articles")
        print(f"{'='*60}\n")
        
        article_list = self.search_articles_deep(query, target_articles)
        
        dataset = []
        total = len(article_list)
        
        print(f"\n📖 Scraping content...")
        
        for i, meta in enumerate(article_list, 1):
            print(f"\n[{i}/{total}] {meta['title'][:60]}...")
            
            data = self.scrape_article(meta['url'])
            
            if data:
                data['search_query'] = query
                data['collection_date'] = datetime.now().isoformat()
                dataset.append(data)
                print(f"   ✅ {data['word_count']} words")
            else:
                print(f"   ❌ Failed")
            
            if i < total:
                print(f"   ⏳ Waiting {rate_limit}s...")
                self.smart_wait(rate_limit, rate_limit + 2)
        
        print(f"\n{'='*60}")
        print(f"✅ Collected {len(dataset)}/{target_articles}")
        print(f"   Total words: {sum(a['word_count'] for a in dataset):,}")
        print(f"{'='*60}\n")
        
        return dataset
    
    def close(self):
        if self.driver:
            self.driver.quit()


# ============================================
# DATA STORAGE MANAGER
# ============================================

class DataStorage:
    """
    Manages file storage in multiple formats
    """
    
    def __init__(self, base_dir='ft_research_data'):
        import os
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
        print(f"💾 Storage directory: {base_dir}/")
    
    def save_json(self, data, filename):
        """Save to JSON file"""
        filepath = f"{self.base_dir}/{filename}"
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved: {filepath}")
        return filepath
    
    def save_csv(self, data, filename):
        """Save to CSV file"""
        filepath = f"{self.base_dir}/{filename}"
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False, encoding='utf-8')
        print(f"✅ Saved: {filepath}")
        return filepath
    
    def save_sqlite(self, data, topic_name):
        """Save to SQLite database"""
        db_path = f"{self.base_dir}/research.db"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                url TEXT UNIQUE,
                title TEXT,
                author TEXT,
                date TEXT,
                summary TEXT,
                content TEXT,
                word_count INTEGER,
                sentiment REAL,
                collection_date TEXT
            )
        ''')
        
        # Insert articles
        for article in data:
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO articles 
                    (topic, url, title, author, date, summary, content, word_count, collection_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    topic_name,
                    article.get('url'),
                    article.get('title'),
                    article.get('author'),
                    article.get('date'),
                    article.get('summary'),
                    article.get('content'),
                    article.get('word_count'),
                    article.get('collection_date')
                ))
            except sqlite3.IntegrityError:
                pass  # Duplicate
        
        conn.commit()
        conn.close()
        print(f"✅ Saved to database: {db_path}")
        return db_path
    
    def save_all(self, data, topic_name):
        """Save in all formats"""
        safe_name = topic_name.replace(' ', '_').replace('/', '_')
        
        self.save_json(data, f"{safe_name}_dataset.json")
        self.save_csv(data, f"{safe_name}_dataset.csv")
        self.save_sqlite(data, topic_name)
        
        print(f"\n✅ Saved '{topic_name}' in 3 formats")


# ============================================
# TREND ANALYZER
# ============================================

class TrendAnalyzer:
    def __init__(self):
        self.articles = []
    
    def load_articles(self, articles):
        self.articles = articles
        print(f"📊 Loaded {len(articles)} articles")
    
    def analyze_sentiment(self):
        if not HAS_ANALYSIS:
            print("❌ Install: pip install textblob")
            return None
        
        print("\n📈 Sentiment analysis...")
        
        results = []
        for article in self.articles:
            text = article.get('content', '')
            if text:
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity
                
                results.append({
                    'date': article.get('date'),
                    'title': article.get('title'),
                    'sentiment': sentiment,
                    'word_count': article.get('word_count', 0)
                })
        
        df = pd.DataFrame(results)
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df = df.dropna(subset=['date']).sort_values('date')
        
        print(f"✅ Analyzed {len(df)} articles")
        print(f"   Avg sentiment: {df['sentiment'].mean():.3f}")
        print(f"   Positive: {(df['sentiment'] > 0.1).sum()}")
        print(f"   Negative: {(df['sentiment'] < -0.1).sum()}")
        print(f"   Neutral: {((df['sentiment'] >= -0.1) & (df['sentiment'] <= 0.1)).sum()}")
        
        return df
    
    def extract_themes(self, top_n=30):
        print(f"\n🔑 Extracting themes...")
        
        all_text = []
        for article in self.articles:
            text = f"{article.get('title', '')} {article.get('content', '')}"
            all_text.append(text.lower())
        
        combined = ' '.join(all_text)
        words = re.findall(r'\b[a-z]{4,}\b', combined)
        
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                     'of', 'with', 'by', 'from', 'is', 'was', 'are', 'been', 'be', 'have',
                     'has', 'had', 'will', 'would', 'could', 'should', 'this', 'that',
                     'said', 'says', 'also', 'more', 'their', 'them', 'than', 'into'}
        
        words = [w for w in words if w not in stop_words]
        word_counts = Counter(words)
        themes = word_counts.most_common(top_n)
        
        print("✅ Top themes:")
        for i, (word, count) in enumerate(themes[:15], 1):
            print(f"   {i:2}. {word:20} ({count})")
        
        return themes
    
    def analyze_timeline(self):
        print("\n📅 Timeline analysis...")
        
        dates = [a.get('date') for a in self.articles if a.get('date')]
        
        if not dates:
            print("❌ No dates")
            return None
        
        df = pd.DataFrame({'date': dates})
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df = df.dropna(subset=['date'])
        df['count'] = 1
        
        weekly = df.set_index('date').resample('W')['count'].sum()
        
        print(f"✅ {weekly.index.min().date()} to {weekly.index.max().date()}")
        print(f"   Total: {weekly.sum()}")
        print(f"   Avg/week: {weekly.mean():.1f}")
        print(f"   Peak: {weekly.idxmax().date()} ({int(weekly.max())} articles)")
        
        return weekly
    
    def generate_report(self, storage, topic_name):
        print(f"\n{'='*60}")
        print("📊 GENERATING REPORT")
        print(f"{'='*60}\n")
        
        sentiment_df = self.analyze_sentiment()
        themes = self.extract_themes(30)
        timeline = self.analyze_timeline()
        
        report = {
            'metadata': {
                'topic': topic_name,
                'generated_at': datetime.now().isoformat(),
                'total_articles': len(self.articles),
                'total_words': sum(a.get('word_count', 0) for a in self.articles),
            },
            'sentiment': {
                'average': float(sentiment_df['sentiment'].mean()) if sentiment_df is not None else None,
                'positive_count': int((sentiment_df['sentiment'] > 0.1).sum()) if sentiment_df is not None else 0,
                'negative_count': int((sentiment_df['sentiment'] < -0.1).sum()) if sentiment_df is not None else 0,
                'neutral_count': int(((sentiment_df['sentiment'] >= -0.1) & (sentiment_df['sentiment'] <= 0.1)).sum()) if sentiment_df is not None else 0,
            },
            'themes': [{'theme': w, 'count': c} for w, c in themes],
            'timeline': {
                'peak_week': timeline.idxmax().isoformat() if timeline is not None and len(timeline) > 0 else None,
                'peak_count': int(timeline.max()) if timeline is not None else 0
            }
        }
        
        safe_name = topic_name.replace(' ', '_').replace('/', '_')
        storage.save_json(report, f"{safe_name}_report.json")
        
        print(f"\n{'='*60}")
        print("📋 SUMMARY")
        print(f"{'='*60}")
        print(f"Articles: {report['metadata']['total_articles']}")
        print(f"Words: {report['metadata']['total_words']:,}")
        print(f"Sentiment: {report['sentiment']['average']:.3f}")
        print(f"Top themes: {', '.join([t['theme'] for t in themes[:5]])}")
        print(f"{'='*60}\n")
        
        return report, sentiment_df, timeline
    
    def visualize(self, sentiment_df, timeline, storage, topic_name):
        if not HAS_ANALYSIS:
            return
        
        print("\n📊 Creating charts...")
        
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        
        if sentiment_df is not None and 'date' in sentiment_df.columns:
            sentiment_df.set_index('date')['sentiment'].plot(ax=axes[0], marker='o', color='blue', alpha=0.7)
            axes[0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
            axes[0].set_title(f'Sentiment: {topic_name}', fontweight='bold')
            axes[0].set_ylabel('Sentiment')
            axes[0].grid(True, alpha=0.3)
        
        if sentiment_df is not None:
            sentiment_df['sentiment'].hist(ax=axes[1], bins=20, color='green', alpha=0.7)
            axes[1].axvline(x=0, color='red', linestyle='--', alpha=0.5)
            axes[1].set_title('Distribution', fontweight='bold')
            axes[1].set_xlabel('Sentiment')
            axes[1].grid(True, alpha=0.3)
        
        if timeline is not None:
            timeline.plot(ax=axes[2], kind='bar', color='orange', alpha=0.7)
            axes[2].set_title('Volume', fontweight='bold')
            axes[2].set_ylabel('Articles')
            axes[2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        safe_name = topic_name.replace(' ', '_').replace('/', '_')
        filepath = f"{storage.base_dir}/{safe_name}_trends.png"
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {filepath}")
        plt.close()


# ============================================
# RESEARCH RUNNER
# ============================================

def research_financial_crises():
    """
    Main research function: Black swans, systemic crises, emerging markets
    """
    
    # Define research topics
    topics = [
        ("black swan events financial", 40),
        ("systemic crisis banking", 40),
        ("BRICS emerging markets success", 30),
        ("Venezuela economic crisis", 30),
        ("South America debt crisis", 30),
        ("emerging market failures", 30),
    ]
    
    scraper = FTResearchScraper(headless=False, use_profile=True)
    storage = DataStorage(base_dir='financial_crisis_research')
    
    try:
        # Login
        email = input("Enter FT email: ")
        password = input("Enter FT password: ")
        
        if not scraper.login(email, password):
            print("❌ Login failed")
            return
        
        # Collect and analyze each topic
        for query, target in topics:
            print(f"\n{'='*70}")
            print(f"🔬 RESEARCHING: {query}")
            print(f"{'='*70}")
            
            # Collect dataset
            dataset = scraper.collect_dataset(query, target_articles=target, rate_limit=5)
            
            if not dataset:
                print(f"⚠️ No data for {query}")
                continue
            
            # Save raw data
            storage.save_all(dataset, query)
            
            # Analyze trends
            analyzer = TrendAnalyzer()
            analyzer.load_articles(dataset)
            report, sentiment_df, timeline = analyzer.generate_report(storage, query)
            analyzer.visualize(sentiment_df, timeline, storage, query)
            
            print(f"\n✅ Completed: {query}")
            print(f"   Articles: {len(dataset)}")
            print(f"   Sentiment: {report['sentiment']['average']:.3f}")
        
        print(f"\n{'='*70}")
        print("🎉 RESEARCH COMPLETE!")
        print(f"{'='*70}")
        print(f"\n📂 All data saved in: financial_crisis_research/")
        print("\nFiles per topic:")
        print("  • {topic}_dataset.json  - Full article data")
        print("  • {topic}_dataset.csv   - Spreadsheet format")
        print("  • {topic}_report.json   - Analysis report")
        print("  • {topic}_trends.png    - Visualizations")
        print("\n  • research.db           - SQLite database (all topics)")
        
    finally:
        scraper.close()


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║   FT Financial Crisis & Emerging Markets Research Tool        ║
    ╚═══════════════════════════════════════════════════════════════╝
    
    📚 RESEARCH TOPICS:
    
    1. Black Swan Events - Rare, high-impact financial events
    2. Systemic Crises - Banking system failures
    3. BRICS Success - Emerging market growth stories
    4. Venezuela Crisis - Economic collapse case study
    5. South America - Regional debt crises
    6. Emerging Market Failures - Comparative analysis
    
    📊 OUTPUT FILES (per topic):
    
    • {topic}_dataset.json  - Complete article data
    • {topic}_dataset.csv   - Excel-compatible format
    • {topic}_report.json   - Trend analysis
    • {topic}_trends.png    - 3 visualizations
    • research.db           - SQLite database (all data)
    
    🚀 USAGE:
    
    >>> research_financial_crises()
    
    This will collect 30-40 articles per topic and generate
    comprehensive trend reports with sentiment analysis.
    """)
    
    # Uncomment to run:
    # research_financial_crises()