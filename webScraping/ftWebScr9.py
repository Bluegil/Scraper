"""
FT Trend Analysis Tool (No API Required)
=========================================

Advanced web scraping with comprehensive trend analysis

Installation:
pip install selenium beautifulsoup4 pandas matplotlib seaborn textblob undetected-chromedriver
"""

import time
import json
import re
from datetime import datetime, timedelta
from collections import Counter
import pandas as pd
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup

# For trend analysis
try:
    from textblob import TextBlob
    import matplotlib.pyplot as plt
    import seaborn as sns
    HAS_ANALYSIS = True
except ImportError:
    print("⚠️ Install analysis tools: pip install textblob matplotlib seaborn")
    HAS_ANALYSIS = False

try:
    import undetected_chromedriver as uc
    HAS_UC = True
except ImportError:
    from selenium import webdriver
    HAS_UC = False


# ============================================
# ENHANCED SCRAPER WITH DEEP COLLECTION
# ============================================

class FTDeepScraper:
    """
    Enhanced FT scraper for collecting large article datasets
    """
    
    def __init__(self, headless=False, use_profile=True):
        print("🚀 Initializing FT Deep Scraper...")
        
        if HAS_UC:
            options = uc.ChromeOptions()
        else:
            from selenium.webdriver.chrome.options import Options
            options = Options()
        
        # Basic options that work with all Chrome versions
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
        
        # Try different initialization methods
        try:
            if HAS_UC:
                # Undetected chrome with minimal options
                self.driver = uc.Chrome(
                    options=options, 
                    version_main=None,
                    driver_executable_path=None,
                    use_subprocess=False
                )
                print("✅ Using undetected-chromedriver")
            else:
                raise ImportError("Fallback to standard driver")
        except Exception as e:
            print(f"⚠️ Undetected Chrome failed: {str(e)[:100]}")
            print("🔄 Trying standard ChromeDriver...")
            
            try:
                from selenium import webdriver
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager
                
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                print("✅ Using standard ChromeDriver")
            except Exception as e2:
                print(f"⚠️ webdriver-manager failed: {str(e2)[:100]}")
                print("🔄 Trying system ChromeDriver...")
                
                from selenium import webdriver
                self.driver = webdriver.Chrome(options=options)
                print("✅ Using system ChromeDriver")
        
        self.driver.set_page_load_timeout(30)
        self.driver.implicitly_wait(5)
        
        print("✅ Browser initialized")
    
    def smart_wait(self, min_sec=2, max_sec=5):
        """Random human-like delays"""
        import random
        time.sleep(random.uniform(min_sec, max_sec))
    
    def accept_cookies(self):
        """Accept cookies"""
        try:
            button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept')]"))
            )
            button.click()
            self.smart_wait(1, 2)
        except:
            pass
    
    def login(self, email, password):
        """Simple login"""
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
        
        # Email
        try:
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "enter-email"))
            )
            email_input.send_keys(email)
            
            continue_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            continue_btn.click()
            self.smart_wait(2, 3)
        except Exception as e:
            print(f"⚠️ Email step: {e}")
        
        # Password
        try:
            password_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "enter-password"))
            )
            password_input.send_keys(password)
            
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            submit_btn.click()
            self.smart_wait(4, 6)
        except Exception as e:
            print(f"⚠️ Password step: {e}")
        
        if "myft" in self.driver.current_url.lower():
            print("✅ Login successful")
            return True
        
        print("⚠️ Login uncertain")
        return False
    
    def search_articles_deep(self, query, target_articles=100):
        """
        Deep search - loads multiple pages to get more articles
        
        Args:
            query (str): Search term
            target_articles (int): Target number of articles
        
        Returns:
            list: Article metadata
        """
        print(f"\n🔍 Deep search for: '{query}'")
        print(f"Target: {target_articles} articles")
        
        all_articles = []
        page = 1
        
        while len(all_articles) < target_articles and page <= 10:
            print(f"\n📄 Loading search page {page}...")
            
            # FT search with page parameter
            search_url = f"https://www.ft.com/search?q={query.replace(' ', '+')}&page={page}"
            self.driver.get(search_url)
            self.smart_wait(3, 5)
            self.accept_cookies()
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find articles on this page
            result_selectors = [
                'a.js-teaser-heading-link',
                'a[data-trackable="heading-link"]',
                'div.o-teaser__heading a',
            ]
            
            found_links = []
            for selector in result_selectors:
                found_links = soup.select(selector)
                if found_links:
                    break
            
            page_articles = 0
            for link in found_links:
                href = link.get('href')
                if href and '/content/' in href:
                    if not href.startswith('http'):
                        href = f"https://www.ft.com{href}"
                    
                    # Avoid duplicates
                    if href not in [a['url'] for a in all_articles]:
                        title = link.get_text(strip=True)
                        
                        # Try to get date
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
            
            print(f"   Found {page_articles} articles on page {page}")
            print(f"   Total collected: {len(all_articles)}/{target_articles}")
            
            # Stop if no articles found on this page
            if page_articles == 0:
                print("   No more articles found")
                break
            
            # Check if we have enough
            if len(all_articles) >= target_articles:
                break
            
            page += 1
            
            # Longer delay between pages to avoid rate limiting
            self.smart_wait(5, 8)
        
        print(f"\n✅ Collected {len(all_articles)} article URLs")
        return all_articles[:target_articles]
    
    def scrape_article_detailed(self, url):
        """
        Scrape article with detailed content extraction
        """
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
                'content_paragraphs': [],
                'topics': [],
                'word_count': 0
            }
            
            # Title
            title = soup.find('h1', class_='o-topper__headline') or soup.find('h1')
            if title:
                data['title'] = title.get_text(strip=True)
            
            # Author
            author = soup.find('a', class_='o-topper__author')
            if author:
                data['author'] = author.get_text(strip=True)
            
            # Date
            date = soup.find('time')
            if date:
                data['date'] = date.get('datetime') or date.get_text(strip=True)
            
            # Summary
            summary = soup.find('p', class_='o-topper__standfirst')
            if summary:
                data['summary'] = summary.get_text(strip=True)
            
            # Content - get individual paragraphs
            article_body = soup.find('div', class_='article__content-body') or soup.find('article')
            
            if article_body:
                paragraphs = article_body.find_all('p')
                content_parts = []
                
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if len(text) > 30:
                        content_parts.append(text)
                        data['content_paragraphs'].append(text)
                
                data['content'] = '\n\n'.join(content_parts)
                data['word_count'] = len(data['content'].split())
            
            # Topics
            topics = soup.find_all('a', class_='o-topper__topic')
            data['topics'] = [t.get_text(strip=True) for t in topics]
            
            return data
            
        except Exception as e:
            print(f"   ⚠️ Error: {str(e)[:50]}")
            return None
    
    def collect_dataset(self, query, target_articles=50, rate_limit_delay=3):
        """
        Collect complete dataset for a query
        
        Args:
            query (str): Search term
            target_articles (int): How many articles to collect
            rate_limit_delay (int): Seconds between article scrapes
        
        Returns:
            list: Complete article dataset
        """
        print(f"\n{'='*60}")
        print(f"📊 COLLECTING DATASET")
        print(f"Query: {query}")
        print(f"Target: {target_articles} articles")
        print(f"{'='*60}\n")
        
        # Step 1: Get article URLs
        article_list = self.search_articles_deep(query, target_articles)
        
        # Step 2: Scrape full content
        dataset = []
        total = len(article_list)
        
        print(f"\n📖 Scraping full article content...")
        
        for i, article_meta in enumerate(article_list, 1):
            print(f"\n[{i}/{total}] {article_meta['title'][:60]}...")
            
            full_data = self.scrape_article_detailed(article_meta['url'])
            
            if full_data:
                # Add search metadata
                full_data['search_query'] = query
                full_data['collection_date'] = datetime.now().isoformat()
                dataset.append(full_data)
                print(f"   ✅ Words: {full_data['word_count']}")
            else:
                print(f"   ❌ Failed")
            
            # Rate limiting
            if i < total:
                print(f"   ⏳ Waiting {rate_limit_delay}s...")
                self.smart_wait(rate_limit_delay, rate_limit_delay + 2)
        
        print(f"\n{'='*60}")
        print(f"✅ Dataset collection complete!")
        print(f"   Collected: {len(dataset)}/{target_articles} articles")
        print(f"   Total words: {sum(a['word_count'] for a in dataset):,}")
        print(f"{'='*60}\n")
        
        return dataset
    
    def close(self):
        if self.driver:
            self.driver.quit()


# ============================================
# TREND ANALYZER (NO API)
# ============================================

class TrendAnalyzer:
    """
    Comprehensive trend analysis for scraped articles
    """
    
    def __init__(self):
        self.articles = []
    
    def load_articles(self, articles):
        """Load article dataset"""
        self.articles = articles
        print(f"📊 Loaded {len(articles)} articles for analysis")
    
    def analyze_sentiment(self):
        """Sentiment analysis over time"""
        if not HAS_ANALYSIS:
            print("❌ Install: pip install textblob")
            return None
        
        print("\n📈 Analyzing sentiment...")
        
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
        print(f"   Average sentiment: {df['sentiment'].mean():.3f}")
        print(f"   Positive articles: {(df['sentiment'] > 0.1).sum()}")
        print(f"   Negative articles: {(df['sentiment'] < -0.1).sum()}")
        print(f"   Neutral articles: {((df['sentiment'] >= -0.1) & (df['sentiment'] <= 0.1)).sum()}")
        
        return df
    
    def extract_key_themes(self, top_n=30):
        """Extract main themes and keywords"""
        print(f"\n🔑 Extracting top {top_n} themes...")
        
        # Combine all text
        all_text = []
        for article in self.articles:
            text = f"{article.get('title', '')} {article.get('content', '')}"
            all_text.append(text.lower())
        
        combined = ' '.join(all_text)
        
        # Extract words
        words = re.findall(r'\b[a-z]{4,}\b', combined)
        
        # Common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                     'of', 'with', 'by', 'from', 'is', 'was', 'are', 'been', 'be', 'have',
                     'has', 'had', 'will', 'would', 'could', 'should', 'this', 'that',
                     'said', 'says', 'also', 'more', 'their', 'them', 'than', 'into',
                     'which', 'were', 'been', 'about', 'other', 'some', 'such', 'what'}
        
        words = [w for w in words if w not in stop_words]
        
        word_counts = Counter(words)
        top_themes = word_counts.most_common(top_n)
        
        print("✅ Top themes:")
        for i, (word, count) in enumerate(top_themes[:15], 1):
            print(f"   {i:2}. {word:20} ({count:3})")
        
        return top_themes
    
    def analyze_coverage_timeline(self):
        """Analyze article volume over time"""
        print("\n📅 Analyzing coverage timeline...")
        
        dates = [a.get('date') for a in self.articles if a.get('date')]
        
        if not dates:
            print("❌ No dates available")
            return None
        
        df = pd.DataFrame({'date': dates})
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df = df.dropna(subset=['date'])
        df['count'] = 1
        
        # Weekly volume
        weekly = df.set_index('date').resample('W')['count'].sum()
        
        print(f"✅ Timeline: {weekly.index.min().date()} to {weekly.index.max().date()}")
        print(f"   Total articles: {weekly.sum()}")
        print(f"   Avg per week: {weekly.mean():.1f}")
        print(f"   Peak week: {weekly.idxmax().date()} ({int(weekly.max())} articles)")
        
        return weekly
    
    def generate_comprehensive_report(self, save_to='trend_report.json'):
        """Generate detailed trend report"""
        print(f"\n{'='*60}")
        print("📊 GENERATING COMPREHENSIVE TREND REPORT")
        print(f"{'='*60}\n")
        
        # Run all analyses
        sentiment_df = self.analyze_sentiment()
        themes = self.extract_key_themes(30)
        timeline = self.analyze_coverage_timeline()
        
        # Compile report
        report = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'total_articles': len(self.articles),
                'total_words': sum(a.get('word_count', 0) for a in self.articles),
                'date_range': {
                    'start': sentiment_df['date'].min().isoformat() if sentiment_df is not None and 'date' in sentiment_df.columns else None,
                    'end': sentiment_df['date'].max().isoformat() if sentiment_df is not None and 'date' in sentiment_df.columns else None
                }
            },
            'sentiment_analysis': {
                'average_sentiment': float(sentiment_df['sentiment'].mean()) if sentiment_df is not None else None,
                'positive_count': int((sentiment_df['sentiment'] > 0.1).sum()) if sentiment_df is not None else 0,
                'negative_count': int((sentiment_df['sentiment'] < -0.1).sum()) if sentiment_df is not None else 0,
                'neutral_count': int(((sentiment_df['sentiment'] >= -0.1) & (sentiment_df['sentiment'] <= 0.1)).sum()) if sentiment_df is not None else 0,
                'trend': 'positive' if sentiment_df is not None and sentiment_df['sentiment'].mean() > 0 else 'negative'
            },
            'key_themes': [{'theme': word, 'count': count} for word, count in themes],
            'coverage_timeline': {
                'total_articles': int(timeline.sum()) if timeline is not None else 0,
                'average_per_week': float(timeline.mean()) if timeline is not None else 0,
                'peak_week': timeline.idxmax().isoformat() if timeline is not None and len(timeline) > 0 else None,
                'peak_count': int(timeline.max()) if timeline is not None else 0
            },
            'articles': self.articles
        }
        
        # Save
        with open(save_to, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Report saved: {save_to}")
        
        # Print summary
        print(f"\n{'='*60}")
        print("📋 TREND SUMMARY")
        print(f"{'='*60}")
        print(f"Articles analyzed: {report['metadata']['total_articles']}")
        print(f"Total words: {report['metadata']['total_words']:,}")
        print(f"Average sentiment: {report['sentiment_analysis']['average_sentiment']:.3f} ({report['sentiment_analysis']['trend']})")
        print(f"Positive/Negative/Neutral: {report['sentiment_analysis']['positive_count']}/{report['sentiment_analysis']['negative_count']}/{report['sentiment_analysis']['neutral_count']}")
        print(f"Top 5 themes: {', '.join([t['theme'] for t in themes[:5]])}")
        print(f"Peak coverage: {report['coverage_timeline']['peak_week']}")
        print(f"{'='*60}\n")
        
        return report
    
    def visualize_trends(self, sentiment_df, timeline, save_to='trends.png'):
        """Create visualizations"""
        if not HAS_ANALYSIS:
            print("❌ Install: pip install matplotlib seaborn")
            return
        
        print(f"\n📊 Creating visualizations...")
        
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        
        # Sentiment over time
        if sentiment_df is not None and 'date' in sentiment_df.columns:
            sentiment_df.set_index('date')['sentiment'].plot(ax=axes[0], marker='o', color='blue', alpha=0.7)
            axes[0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
            axes[0].set_title('Sentiment Over Time', fontsize=14, fontweight='bold')
            axes[0].set_ylabel('Sentiment Score')
            axes[0].grid(True, alpha=0.3)
        
        # Sentiment distribution
        if sentiment_df is not None:
            sentiment_df['sentiment'].hist(ax=axes[1], bins=20, color='green', alpha=0.7)
            axes[1].axvline(x=0, color='red', linestyle='--', alpha=0.5)
            axes[1].set_title('Sentiment Distribution', fontsize=14, fontweight='bold')
            axes[1].set_xlabel('Sentiment Score')
            axes[1].set_ylabel('Frequency')
            axes[1].grid(True, alpha=0.3)
        
        # Volume timeline
        if timeline is not None:
            timeline.plot(ax=axes[2], kind='bar', color='orange', alpha=0.7)
            axes[2].set_title('Article Volume Over Time', fontsize=14, fontweight='bold')
            axes[2].set_ylabel('Number of Articles')
            axes[2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_to, dpi=300, bbox_inches='tight')
        print(f"✅ Visualization saved: {save_to}")
        plt.close()


# ============================================
# COMPLETE USAGE EXAMPLE
# ============================================

def example_full_trend_analysis():
    """
    Complete example: Scrape + Analyze trends
    """
    
    # Initialize scraper
    scraper = FTDeepScraper(headless=False, use_profile=True)
    
    try:
        # Login
        scraper.login("edghunt01@gmail.com", "SafeBet24")
        
        # === COLLECT DATASETS FOR MULTIPLE TOPICS ===
        
        topics = [
            ("Sam Bankman-Fried", 30),
            ("Federal Reserve interest rates", 30),
        ]
        
        all_datasets = {}
        
        for query, target in topics:
            print(f"\n{'='*60}")
            print(f"Collecting: {query}")
            print(f"{'='*60}")
            
            dataset = scraper.collect_dataset(query, target_articles=target, rate_limit_delay=5)
            all_datasets[query] = dataset
            
            # Save individual dataset
            with open(f"{query.replace(' ', '_')}_dataset.json", 'w', encoding='utf-8') as f:
                json.dump(dataset, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Saved: {query.replace(' ', '_')}_dataset.json")
        
        # === ANALYZE EACH TOPIC ===
        
        for query, dataset in all_datasets.items():
            print(f"\n{'='*60}")
            print(f"ANALYZING: {query}")
            print(f"{'='*60}")
            
            analyzer = TrendAnalyzer()
            analyzer.load_articles(dataset)
            
            # Generate report
            report = analyzer.generate_comprehensive_report(
                save_to=f"{query.replace(' ', '_')}_report.json"
            )
            
            # Create visualizations
            sentiment_df = analyzer.analyze_sentiment()
            timeline = analyzer.analyze_coverage_timeline()
            analyzer.visualize_trends(
                sentiment_df, 
                timeline, 
                save_to=f"{query.replace(' ', '_')}_trends.png"
            )
        
        print(f"\n{'='*60}")
        print("🎉 COMPLETE! All trends analyzed")
        print(f"{'='*60}")
        
    finally:
        scraper.close()


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   FT Trend Analyzer (No API)           ║
    ║   Deep Scraping + Trend Analysis       ║
    ╚════════════════════════════════════════╝
    
    🚀 FEATURES:
    
    ✅ Deep article collection (50-100+ articles per topic)
    ✅ Multi-page search (loads 10+ pages of results)
    ✅ Detailed content extraction (full paragraphs)
    ✅ Sentiment analysis over time
    ✅ Theme/keyword extraction
    ✅ Coverage timeline analysis
    ✅ Comprehensive JSON reports
    ✅ Beautiful visualizations
    ✅ Rate limiting to avoid blocks
    
    ═══════════════════════════════════════════════════════════
    📊 OUTPUT FILES:
    ═══════════════════════════════════════════════════════════
    
    For each topic:
    • {topic}_dataset.json     - Full article dataset
    • {topic}_report.json       - Trend analysis report
    • {topic}_trends.png        - Visualization charts
    
    ═══════════════════════════════════════════════════════════
    🎯 USAGE:
    ═══════════════════════════════════════════════════════════
    
    Run the complete example:
    >>> example_full_trend_analysis()
    
    This will:
    1. Login to FT
    2. Collect 30+ articles for each topic
    3. Analyze sentiment trends
    4. Extract key themes
    5. Generate reports and charts
    """)
    
    # Uncomment to run:
    example_full_trend_analysis()