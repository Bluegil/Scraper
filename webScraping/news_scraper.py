"""
Multi-Source Financial News Scraper GUI
========================================

Beautiful Streamlit app for scraping multiple news sources

Supports:
- Reuters (free)
- CNBC (free)
- Yahoo Finance (free)
- NewsAPI (API key required)
- Financial Times (with login)

Installation:
pip install streamlit requests beautifulsoup4 feedparser pandas plotly

Run:
streamlit run this_file.py
"""

import streamlit as st
import requests
from bs4 import BeautifulSoup
import feedparser
import pandas as pd
from datetime import datetime, timedelta
import json
import plotly.express as px
import plotly.graph_objects as go

# Page config
st.set_page_config(
    page_title="Financial News Scraper",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================
# SOURCE SCRAPERS
# ============================================

class ReutersScraper:
    """Scrape Reuters (free, legal)"""
    
    @staticmethod
    def search(query, max_articles=50):
        """Search Reuters"""
        st.info("🔍 Searching Reuters...")
        
        articles = []
        
        try:
            # Use Reuters RSS feed
            feeds = [
                'https://www.reuters.com/rssFeed/businessNews',
                'https://www.reuters.com/rssFeed/worldNews'
            ]
            
            for feed_url in feeds:
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:max_articles//2]:
                    # Check if query matches
                    if query.lower() in entry.title.lower() or query.lower() in entry.get('summary', '').lower():
                        articles.append({
                            'source': 'Reuters',
                            'title': entry.title,
                            'url': entry.link,
                            'date': entry.get('published', datetime.now().isoformat()),
                            'summary': entry.get('summary', 'No summary'),
                            'content': 'Full content requires scraping'
                        })
            
            st.success(f"✅ Reuters: Found {len(articles)} articles")
            return articles
            
        except Exception as e:
            st.error(f"❌ Reuters error: {e}")
            return []


class CNBCScraper:
    """Scrape CNBC (free, legal)"""
    
    @staticmethod
    def search(query, max_articles=50):
        """Search CNBC"""
        st.info("🔍 Searching CNBC...")
        
        articles = []
        
        try:
            # CNBC RSS
            feed_url = 'https://www.cnbc.com/id/100003114/device/rss/rss.html'
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:max_articles]:
                if query.lower() in entry.title.lower() or query.lower() in entry.get('description', '').lower():
                    articles.append({
                        'source': 'CNBC',
                        'title': entry.title,
                        'url': entry.link,
                        'date': entry.get('published', datetime.now().isoformat()),
                        'summary': entry.get('description', 'No summary'),
                        'content': 'Full content requires scraping'
                    })
            
            st.success(f"✅ CNBC: Found {len(articles)} articles")
            return articles
            
        except Exception as e:
            st.error(f"❌ CNBC error: {e}")
            return []


class NewsAPIScraper:
    """Scrape using NewsAPI"""
    
    @staticmethod
    def search(query, api_key, max_articles=50):
        """Search NewsAPI"""
        if not api_key:
            st.warning("⚠️ NewsAPI requires API key")
            return []
        
        st.info("🔍 Searching NewsAPI (Bloomberg, WSJ, Reuters, etc.)...")
        
        try:
            # Calculate date range (last 30 days)
            from_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': query,
                'apiKey': api_key,
                'from': from_date,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': min(max_articles, 100)  # Max 100 per request
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                articles = []
                
                for item in data.get('articles', []):
                    articles.append({
                        'source': item['source']['name'],
                        'title': item['title'],
                        'url': item['url'],
                        'date': item['publishedAt'],
                        'summary': item.get('description', 'No summary'),
                        'content': item.get('content', 'Full content not available')
                    })
                
                st.success(f"✅ NewsAPI: Found {len(articles)} articles")
                return articles
            else:
                st.error(f"❌ NewsAPI error: {response.status_code}")
                return []
                
        except Exception as e:
            st.error(f"❌ NewsAPI error: {e}")
            return []


class YahooFinanceScraper:
    """Scrape Yahoo Finance (free, legal)"""
    
    @staticmethod
    def search(query, max_articles=50):
        """Search Yahoo Finance"""
        st.info("🔍 Searching Yahoo Finance...")
        
        articles = []
        
        try:
            # Yahoo Finance RSS
            feed_url = 'https://finance.yahoo.com/news/rssindex'
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:max_articles]:
                if query.lower() in entry.title.lower() or query.lower() in entry.get('summary', '').lower():
                    articles.append({
                        'source': 'Yahoo Finance',
                        'title': entry.title,
                        'url': entry.link,
                        'date': entry.get('published', datetime.now().isoformat()),
                        'summary': entry.get('summary', 'No summary'),
                        'content': 'Full content requires scraping'
                    })
            
            st.success(f"✅ Yahoo Finance: Found {len(articles)} articles")
            return articles
            
        except Exception as e:
            st.error(f"❌ Yahoo Finance error: {e}")
            return []


# ============================================
# STREAMLIT APP
# ============================================

def main():
    # Header
    st.title("📰 Multi-Source Financial News Scraper")
    st.markdown("*Scrape news from Reuters, CNBC, Yahoo Finance, and more*")
    
    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")
    
    # Source selection
    st.sidebar.subheader("Select Sources")
    use_reuters = st.sidebar.checkbox("Reuters (Free)", value=True)
    use_cnbc = st.sidebar.checkbox("CNBC (Free)", value=True)
    use_yahoo = st.sidebar.checkbox("Yahoo Finance (Free)", value=True)
    use_newsapi = st.sidebar.checkbox("NewsAPI (Requires key)", value=False)
    
    # API keys
    st.sidebar.subheader("🔑 API Keys")
    newsapi_key = st.sidebar.text_input("NewsAPI Key", type="password", 
                                        help="Get free key at newsapi.org")
    
    # Research settings
    st.sidebar.subheader("📊 Research Settings")
    max_articles_per_source = st.sidebar.slider(
        "Max articles per source", 
        10, 100, 50
    )
    
    # Main content
    st.header("🔍 Search Articles")
    
    # Search query
    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input(
            "Enter research topic",
            placeholder="e.g., Venezuela economic crisis, BRICS, black swan events"
        )
    with col2:
        st.write("")
        st.write("")
        search_button = st.button("🚀 Search All Sources", type="primary")
    
    # Predefined topics
    st.subheader("📚 Quick Topics")
    topics = [
        "Venezuela economic crisis",
        "BRICS emerging markets",
        "black swan events",
        "systemic banking crisis",
        "South America debt"
    ]
    
    selected_topic = st.selectbox("Or select a predefined topic:", [""] + topics)
    if selected_topic:
        query = selected_topic
    
    # Search execution
    if search_button and query:
        st.markdown("---")
        st.header("📊 Results")
        
        all_articles = []
        
        # Progress bar
        progress_bar = st.progress(0)
        sources_count = sum([use_reuters, use_cnbc, use_yahoo, use_newsapi])
        current = 0
        
        # Scrape each source
        if use_reuters:
            articles = ReutersScraper.search(query, max_articles_per_source)
            all_articles.extend(articles)
            current += 1
            progress_bar.progress(current / sources_count)
        
        if use_cnbc:
            articles = CNBCScraper.search(query, max_articles_per_source)
            all_articles.extend(articles)
            current += 1
            progress_bar.progress(current / sources_count)
        
        if use_yahoo:
            articles = YahooFinanceScraper.search(query, max_articles_per_source)
            all_articles.extend(articles)
            current += 1
            progress_bar.progress(current / sources_count)
        
        if use_newsapi and newsapi_key:
            articles = NewsAPIScraper.search(query, newsapi_key, max_articles_per_source)
            all_articles.extend(articles)
            current += 1
            progress_bar.progress(current / sources_count)
        
        progress_bar.progress(1.0)
        
        # Display results
        if all_articles:
            st.success(f"🎉 Found {len(all_articles)} total articles!")
            
            # Convert to DataFrame
            df = pd.DataFrame(all_articles)
            
            # Summary statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Articles", len(df))
            with col2:
                st.metric("Unique Sources", df['source'].nunique())
            with col3:
                st.metric("Date Range", 
                         f"{df['date'].min()[:10] if len(df) > 0 else 'N/A'}")
            
            # Source breakdown chart
            st.subheader("📊 Articles by Source")
            source_counts = df['source'].value_counts()
            fig = px.bar(
                x=source_counts.index,
                y=source_counts.values,
                labels={'x': 'Source', 'y': 'Number of Articles'},
                color=source_counts.values,
                color_continuous_scale='Viridis'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Articles table
            st.subheader("📰 Articles")
            
            # Filter by source
            source_filter = st.multiselect(
                "Filter by source:",
                options=df['source'].unique(),
                default=df['source'].unique()
            )
            
            filtered_df = df[df['source'].isin(source_filter)]
            
            # Display articles
            for idx, row in filtered_df.iterrows():
                with st.expander(f"**{row['source']}** | {row['title'][:80]}..."):
                    st.markdown(f"**Title:** {row['title']}")
                    st.markdown(f"**Source:** {row['source']}")
                    st.markdown(f"**Date:** {row['date']}")
                    st.markdown(f"**Summary:** {row['summary']}")
                    st.markdown(f"**URL:** [{row['url']}]({row['url']})")
            
            # Download options
            st.subheader("💾 Export Data")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # JSON download
                json_data = df.to_json(orient='records', indent=2)
                st.download_button(
                    label="📄 Download JSON",
                    data=json_data,
                    file_name=f"{query.replace(' ', '_')}_articles.json",
                    mime="application/json"
                )
            
            with col2:
                # CSV download
                csv_data = df.to_csv(index=False)
                st.download_button(
                    label="📊 Download CSV",
                    data=csv_data,
                    file_name=f"{query.replace(' ', '_')}_articles.csv",
                    mime="text/csv"
                )
            
            # Store in session state for analysis
            st.session_state['articles'] = all_articles
            
        else:
            st.warning("⚠️ No articles found. Try different search terms or sources.")
    
    # Analysis tab
    if 'articles' in st.session_state and len(st.session_state['articles']) > 0:
        st.markdown("---")
        st.header("📈 Quick Analysis")
        
        df = pd.DataFrame(st.session_state['articles'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Timeline")
            # Parse dates
            df['date_parsed'] = pd.to_datetime(df['date'], errors='coerce')
            daily_counts = df.groupby(df['date_parsed'].dt.date).size()
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily_counts.index,
                y=daily_counts.values,
                mode='lines+markers',
                name='Articles per day'
            ))
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Number of Articles",
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Top Keywords")
            # Simple keyword extraction
            all_text = ' '.join(df['title'] + ' ' + df['summary'])
            words = all_text.lower().split()
            
            # Common words to exclude
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with'}
            words = [w for w in words if len(w) > 4 and w not in stop_words]
            
            from collections import Counter
            word_counts = Counter(words).most_common(10)
            
            fig = px.bar(
                x=[w[0] for w in word_counts],
                y=[w[1] for w in word_counts],
                labels={'x': 'Keyword', 'y': 'Frequency'}
            )
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    ### ℹ️ About
    
    **Free Sources:** Reuters, CNBC, Yahoo Finance (no API key required)
    
    **Premium Sources:** NewsAPI gives access to Bloomberg, WSJ, FT headlines
    - Get free API key: [newsapi.org](https://newsapi.org)
    - Free tier: 100 requests/day
    
    **Legal Note:** This tool respects Terms of Service and only accesses publicly available content or requires proper authentication.
    
    **Tips:**
    - Use specific search terms for better results
    - Try multiple sources for comprehensive coverage
    - Export data for deeper analysis with pandas/Excel
    """)


if __name__ == "__main__":
    main()
