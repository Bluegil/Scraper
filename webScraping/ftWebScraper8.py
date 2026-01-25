"""
FT Trend Analysis Tool
======================

Features:
- FT API integration (official)
- Advanced web scraping (fallback)
- Trend analysis and sentiment tracking
- Time series analysis
- Content aggregation

Installation:
pip install requests beautifulsoup4 selenium pandas matplotlib seaborn textblob undetected-chromedriver
"""

import requests
import json
import time
from datetime import datetime, timedelta
from collections import Counter
import re
import pandas as pd

# For trend analysis
try:
    from textblob import TextBlob
    import matplotlib.pyplot as plt
    import seaborn as sns
    HAS_ANALYSIS = True
except ImportError:
    print("⚠️ Install analysis tools: pip install textblob matplotlib seaborn")
    HAS_ANALYSIS = False


# ============================================
# FT API CLIENT
# ============================================

class FTAPIClient:
    """
    Official Financial Times API Client
    
    Get your API key from: https://developer.ft.com/
    """
    
    def __init__(self, api_key):
        """
        Initialize FT API client
        
        Args:
            api_key (str): Your FT API key
        """
        self.api_key = api_key
        self.base_url = "https://api.ft.com/content"
        self.search_url = "https://api.ft.com/content/search/v1"
        
        self.headers = {
            'X-Api-Key': api_key,
            'Content-Type': 'application/json'
        }
        
        print("✅ FT API Client initialized")
    
    def search_articles(self, query, max_results=100, date_from=None, date_to=None):
        """
        Search articles using FT API
        
        Args:
            query (str): Search query
            max_results (int): Maximum results (up to 100 per request)
            date_from (str): Start date (YYYY-MM-DD)
            date_to (str): End date (YYYY-MM-DD)
        
        Returns:
            list: Article metadata
        """
        print(f"🔍 Searching FT API: '{query}'")
        
        # Build query parameters
        params = {
            'queryString': query,
            'maxResults': min(max_results, 100),
            'offset': 0
        }
        
        if date_from:
            params['fromDate'] = date_from
        if date_to:
            params['toDate'] = date_to
        
        try:
            response = requests.get(
                self.search_url,
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                articles = data.get('results', [])
                print(f"✅ Found {len(articles)} articles via API")
                return articles
            else:
                print(f"❌ API error: {response.status_code}")
                print(f"Response: {response.text}")
                return []
                
        except Exception as e:
            print(f"❌ API request error: {e}")
            return []
    
    def get_article_content(self, article_id):
        """
        Get full article content by ID
        
        Args:
            article_id (str): Article UUID
        
        Returns:
            dict: Full article data
        """
        url = f"{self.base_url}/{article_id}"
        
        try:
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"⚠️ Could not fetch article {article_id}")
                return None
                
        except Exception as e:
            print(f"❌ Error fetching article: {e}")
            return None
    
    def get_articles_batch(self, article_ids):
        """
        Get multiple articles efficiently
        
        Args:
            article_ids (list): List of article UUIDs
        
        Returns:
            list: Article data
        """
        articles = []
        total = len(article_ids)
        
        for i, article_id in enumerate(article_ids, 1):
            print(f"📰 Fetching article {i}/{total}...")
            article = self.get_article_content(article_id)
            if article:
                articles.append(article)
            time.sleep(0.5)  # Rate limiting
        
        print(f"✅ Fetched {len(articles)} articles")
        return articles


# ============================================
# TREND ANALYZER
# ============================================

class FTTrendAnalyzer:
    """
    Analyze trends across FT articles
    """
    
    def __init__(self, api_client=None):
        """
        Initialize trend analyzer
        
        Args:
            api_client: FTAPIClient instance (optional)
        """
        self.api_client = api_client
        self.articles = []
    
    def collect_articles(self, query, days_back=90, max_articles=100):
        """
        Collect articles for analysis
        
        Args:
            query (str): Search query
            days_back (int): How many days to look back
            max_articles (int): Maximum articles to collect
        
        Returns:
            list: Collected articles
        """
        print(f"\n{'='*60}")
        print(f"📊 Collecting articles for trend analysis")
        print(f"Query: {query}")
        print(f"Period: Last {days_back} days")
        print(f"{'='*60}\n")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        date_from = start_date.strftime('%Y-%m-%d')
        date_to = end_date.strftime('%Y-%m-%d')
        
        if self.api_client:
            # Use API
            articles = self.api_client.search_articles(
                query, 
                max_results=max_articles,
                date_from=date_from,
                date_to=date_to
            )
            
            # Get full content for each
            article_ids = [a.get('id') for a in articles if a.get('id')]
            full_articles = self.api_client.get_articles_batch(article_ids[:max_articles])
            
            self.articles = full_articles
        else:
            print("⚠️ No API client - use scraper to collect articles")
            self.articles = []
        
        return self.articles
    
    def extract_text_content(self, article):
        """
        Extract text from article (handles API format)
        
        Args:
            article (dict): Article data
        
        Returns:
            str: Extracted text
        """
        text_parts = []
        
        # API format
        if 'title' in article:
            text_parts.append(article['title'])
        
        if 'standfirst' in article:
            text_parts.append(article['standfirst'])
        
        if 'bodyXML' in article:
            # Remove XML tags
            body = re.sub(r'<[^>]+>', '', article['bodyXML'])
            text_parts.append(body)
        
        # Scraped format
        if 'content' in article:
            text_parts.append(article['content'])
        
        return ' '.join(text_parts)
    
    def analyze_sentiment(self, articles=None):
        """
        Analyze sentiment over time
        
        Args:
            articles (list): Articles to analyze (uses self.articles if None)
        
        Returns:
            pd.DataFrame: Sentiment analysis results
        """
        if not HAS_ANALYSIS:
            print("❌ Install textblob: pip install textblob")
            return None
        
        articles = articles or self.articles
        
        if not articles:
            print("❌ No articles to analyze")
            return None
        
        print("\n📈 Analyzing sentiment...")
        
        sentiment_data = []
        
        for article in articles:
            text = self.extract_text_content(article)
            
            if text:
                # Sentiment analysis
                blob = TextBlob(text)
                sentiment = blob.sentiment.polarity  # -1 to 1
                
                # Extract date
                date = article.get('publishedDate') or article.get('date') or datetime.now().isoformat()
                
                sentiment_data.append({
                    'date': date,
                    'sentiment': sentiment,
                    'title': article.get('title', 'Unknown'),
                    'text_length': len(text)
                })
        
        df = pd.DataFrame(sentiment_data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        print(f"✅ Analyzed {len(df)} articles")
        print(f"   Average sentiment: {df['sentiment'].mean():.3f}")
        print(f"   Sentiment range: {df['sentiment'].min():.3f} to {df['sentiment'].max():.3f}")
        
        return df
    
    def extract_keywords(self, articles=None, top_n=20):
        """
        Extract most common keywords/phrases
        
        Args:
            articles (list): Articles to analyze
            top_n (int): Number of top keywords to return
        
        Returns:
            list: Top keywords with counts
        """
        articles = articles or self.articles
        
        print(f"\n🔑 Extracting top {top_n} keywords...")
        
        all_words = []
        
        # Common words to exclude
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 
                     'to', 'for', 'of', 'with', 'by', 'from', 'is', 'was', 'are',
                     'been', 'be', 'have', 'has', 'had', 'do', 'does', 'did',
                     'will', 'would', 'could', 'should', 'may', 'might', 'can',
                     'this', 'that', 'these', 'those', 'it', 'its', 'their', 'them'}
        
        for article in articles:
            text = self.extract_text_content(article)
            
            # Extract words
            words = re.findall(r'\b[a-z]{4,}\b', text.lower())
            
            # Filter stop words
            words = [w for w in words if w not in stop_words]
            
            all_words.extend(words)
        
        # Count frequencies
        word_counts = Counter(all_words)
        top_keywords = word_counts.most_common(top_n)
        
        print("✅ Top keywords:")
        for word, count in top_keywords[:10]:
            print(f"   {word}: {count}")
        
        return top_keywords
    
    def analyze_volume_over_time(self, articles=None, period='W'):
        """
        Analyze article volume over time
        
        Args:
            articles (list): Articles to analyze
            period (str): Resampling period ('D'=daily, 'W'=weekly, 'M'=monthly)
        
        Returns:
            pd.DataFrame: Article counts by time period
        """
        articles = articles or self.articles
        
        print(f"\n📊 Analyzing article volume (by {period})...")
        
        dates = []
        for article in articles:
            date = article.get('publishedDate') or article.get('date')
            if date:
                dates.append(date)
        
        df = pd.DataFrame({'date': dates})
        df['date'] = pd.to_datetime(df['date'])
        df['count'] = 1
        
        # Resample by period
        volume = df.set_index('date').resample(period)['count'].sum()
        
        print(f"✅ Coverage: {volume.index.min()} to {volume.index.max()}")
        print(f"   Total articles: {volume.sum()}")
        print(f"   Average per period: {volume.mean():.1f}")
        
        return volume
    
    def generate_trend_report(self, articles=None, save_to='trend_report.json'):
        """
        Generate comprehensive trend report
        
        Args:
            articles (list): Articles to analyze
            save_to (str): Output filename
        
        Returns:
            dict: Trend report
        """
        articles = articles or self.articles
        
        print(f"\n{'='*60}")
        print("📊 GENERATING TREND REPORT")
        print(f"{'='*60}\n")
        
        # Run all analyses
        sentiment_df = self.analyze_sentiment(articles)
        keywords = self.extract_keywords(articles, top_n=30)
        volume = self.analyze_volume_over_time(articles, period='W')
        
        # Compile report
        report = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'total_articles': len(articles),
                'date_range': {
                    'start': sentiment_df['date'].min().isoformat() if sentiment_df is not None else None,
                    'end': sentiment_df['date'].max().isoformat() if sentiment_df is not None else None
                }
            },
            'sentiment_analysis': {
                'average_sentiment': float(sentiment_df['sentiment'].mean()) if sentiment_df is not None else None,
                'sentiment_trend': 'positive' if sentiment_df is not None and sentiment_df['sentiment'].mean() > 0 else 'negative',
                'volatility': float(sentiment_df['sentiment'].std()) if sentiment_df is not None else None
            },
            'top_keywords': [{'word': word, 'count': count} for word, count in keywords],
            'volume_trend': {
                'total_articles': int(volume.sum()),
                'average_per_week': float(volume.mean()),
                'peak_week': volume.idxmax().isoformat() if len(volume) > 0 else None,
                'peak_count': int(volume.max())
            }
        }
        
        # Save report
        with open(save_to, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✅ Report saved to: {save_to}")
        
        # Print summary
        print(f"\n{'='*60}")
        print("📋 TREND SUMMARY")
        print(f"{'='*60}")
        print(f"Total articles analyzed: {report['metadata']['total_articles']}")
        print(f"Average sentiment: {report['sentiment_analysis']['average_sentiment']:.3f}")
        print(f"Sentiment trend: {report['sentiment_analysis']['sentiment_trend'].upper()}")
        print(f"Top 5 keywords: {', '.join([k['word'] for k in keywords[:5]])}")
        print(f"Peak coverage week: {report['volume_trend']['peak_week']}")
        print(f"{'='*60}\n")
        
        return report
    
    def plot_trends(self, sentiment_df=None, volume=None, save_to='trends.png'):
        """
        Create visualizations of trends
        
        Args:
            sentiment_df (pd.DataFrame): Sentiment data
            volume (pd.Series): Volume data
            save_to (str): Output filename
        """
        if not HAS_ANALYSIS:
            print("❌ Install matplotlib: pip install matplotlib seaborn")
            return
        
        print(f"\n📊 Creating visualizations...")
        
        fig, axes = plt.subplots(2, 1, figsize=(12, 8))
        
        # Sentiment over time
        if sentiment_df is not None:
            sentiment_df.set_index('date')['sentiment'].plot(ax=axes[0], color='blue', alpha=0.6)
            axes[0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
            axes[0].set_title('Sentiment Over Time')
            axes[0].set_ylabel('Sentiment Score')
            axes[0].grid(True, alpha=0.3)
        
        # Volume over time
        if volume is not None:
            volume.plot(ax=axes[1], kind='bar', color='green', alpha=0.6)
            axes[1].set_title('Article Volume Over Time')
            axes[1].set_ylabel('Number of Articles')
            axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_to, dpi=300, bbox_inches='tight')
        print(f"✅ Visualization saved to: {save_to}")
        
        plt.close()


# ============================================
# USAGE EXAMPLES
# ============================================

def example_with_ft_api():
    """
    Example: Use FT API for trend analysis
    """
    
    # Get your API key from: https://developer.ft.com/
    API_KEY = "your-ft-api-key-here"
    
    # Initialize clients
    api_client = FTAPIClient(API_KEY)
    analyzer = FTTrendAnalyzer(api_client)
    
    # Analyze Sam Bankman-Fried coverage
    print("\n🔍 Analyzing SBF coverage trends...")
    articles = analyzer.collect_articles(
        query="Sam Bankman-Fried",
        days_back=180,  # Last 6 months
        max_articles=100
    )
    
    if articles:
        # Generate comprehensive report
        report = analyzer.generate_trend_report(articles, save_to='sbf_trends.json')
        
        # Create visualizations
        sentiment_df = analyzer.analyze_sentiment(articles)
        volume = analyzer.analyze_volume_over_time(articles, period='W')
        analyzer.plot_trends(sentiment_df, volume, save_to='sbf_trends.png')
        
        print("\n✅ Analysis complete!")
        print(f"   - Report: sbf_trends.json")
        print(f"   - Charts: sbf_trends.png")


def example_compare_topics():
    """
    Example: Compare trends across multiple topics
    """
    
    API_KEY = "your-ft-api-key-here"
    api_client = FTAPIClient(API_KEY)
    
    topics = [
        "Sam Bankman-Fried",
        "Federal Reserve interest rates",
        "AI regulation"
    ]
    
    all_reports = {}
    
    for topic in topics:
        print(f"\n{'='*60}")
        print(f"Analyzing: {topic}")
        print(f"{'='*60}")
        
        analyzer = FTTrendAnalyzer(api_client)
        articles = analyzer.collect_articles(topic, days_back=90, max_articles=50)
        
        if articles:
            report = analyzer.generate_trend_report(
                articles, 
                save_to=f"{topic.replace(' ', '_')}_trends.json"
            )
            all_reports[topic] = report
    
    # Compare reports
    print(f"\n{'='*60}")
    print("📊 COMPARATIVE ANALYSIS")
    print(f"{'='*60}")
    
    for topic, report in all_reports.items():
        print(f"\n{topic}:")
        print(f"  Articles: {report['metadata']['total_articles']}")
        print(f"  Sentiment: {report['sentiment_analysis']['average_sentiment']:.3f}")
        print(f"  Top keyword: {report['top_keywords'][0]['word']}")


def example_without_api():
    """
    Example: Use with scraped data (no API)
    """
    
    print("""
    ⚠️ Without API access, you need to:
    
    1. Use the FTScraperOAuth to scrape articles
    2. Save them to a list
    3. Pass to FTTrendAnalyzer
    
    Example:
    """)
    
    # Simulated scraped articles
    scraped_articles = [
        {
            'title': 'SBF sentenced to 25 years',
            'content': 'Former FTX CEO Sam Bankman-Fried was sentenced...',
            'date': '2024-03-28',
            'url': 'https://...'
        },
        # ... more articles from scraper
    ]
    
    # Analyze
    analyzer = FTTrendAnalyzer()  # No API client
    analyzer.articles = scraped_articles
    
    # Run analysis
    sentiment_df = analyzer.analyze_sentiment()
    keywords = analyzer.extract_keywords()
    report = analyzer.generate_trend_report()


# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════╗
    ║   FT Trend Analysis Tool               ║
    ║   API + Scraping + Analytics           ║
    ╚════════════════════════════════════════╝
    
    🔑 FT API ACCESS:
    
    Get your API key from: https://developer.ft.com/
    The API is the recommended approach:
    ✅ No CAPTCHAs
    ✅ Higher rate limits
    ✅ Structured data
    ✅ Official support
    ✅ More reliable
    
    ═══════════════════════════════════════════════════════════
    📊 TREND ANALYSIS FEATURES:
    ═══════════════════════════════════════════════════════════
    
    ✓ Sentiment analysis over time
    ✓ Keyword extraction and trending terms
    ✓ Article volume tracking
    ✓ Time series analysis
    ✓ Comparative topic analysis
    ✓ Automated report generation
    ✓ Data visualizations
    
    ═══════════════════════════════════════════════════════════
    🚀 USAGE:
    ═══════════════════════════════════════════════════════════
    
    1. With FT API (recommended):
       example_with_ft_api()
    
    2. Compare multiple topics:
       example_compare_topics()
    
    3. With scraped data (no API):
       example_without_api()
    """)
    
    #Uncomment to run:
    example_with_ft_api()
    example_compare_topics()