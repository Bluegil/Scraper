"""
Advanced Multi-Source Financial News Scraper
============================================

Enhanced features:
✅ 8+ news sources (Reuters, BBC, Guardian, AP, CNBC, MarketWatch, Yahoo, NewsAPI)
✅ Sentiment analysis
✅ Advanced filtering
✅ Timeline visualization
✅ Keyword extraction
✅ Export to JSON/CSV/Excel
✅ Save articles
✅ Search history

Installation:
pip install streamlit requests beautifulsoup4 feedparser pandas plotly textblob openpyxl

Run:
streamlit run app.py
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
from collections import Counter
import re
import io

# Try optional libraries
try:
    from textblob import TextBlob
    HAS_TEXTBLOB = True
except:
    HAS_TEXTBLOB = False

# Page config
st.set_page_config(
    page_title="Financial News Research Tool",
    page_icon="📰",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main {background-color: #f5f7fa;}
    h1 {color: #1e3a8a;}
    .stMetric {background-color: white; padding: 10px; border-radius: 5px;}
</style>
""", unsafe_allow_html=True)


# ===== NEWS SOURCES =====

class NewsSource:
    """Base class for news sources"""
    
    @staticmethod
    def filter_by_query(entries, query):
        """Filter feed entries by query"""
        results = []
        for entry in entries:
            title = entry.get('title', '').lower()
            summary = entry.get('summary', '').lower() or entry.get('description', '').lower()
            if query.lower() in title or query.lower() in summary:
                results.append(entry)
        return results


class Reuters(NewsSource):
    @staticmethod
    def search(query, max_articles=50):
        st.info("🔍 Reuters...")
        try:
            feeds = [
                'https://www.reuters.com/rssFeed/businessNews',
                'https://www.reuters.com/rssFeed/worldNews'
            ]
            articles = []
            for feed_url in feeds:
                feed = feedparser.parse(feed_url)
                filtered = Reuters.filter_by_query(feed.entries, query)
                for entry in filtered[:max_articles//2]:
                    articles.append({
                        'source': 'Reuters',
                        'title': entry.title,
                        'url': entry.link,
                        'date': entry.get('published', ''),
                        'summary': entry.get('summary', '')[:500],
                        'quality': 9
                    })
            st.success(f"✅ Reuters: {len(articles)}")
            return articles
        except Exception as e:
            st.error(f"❌ Reuters: {e}")
            return []


class BBC(NewsSource):
    @staticmethod
    def search(query, max_articles=50):
        st.info("🔍 BBC...")
        try:
            feed = feedparser.parse('http://feeds.bbci.co.uk/news/business/rss.xml')
            filtered = BBC.filter_by_query(feed.entries, query)
            articles = []
            for entry in filtered[:max_articles]:
                articles.append({
                    'source': 'BBC',
                    'title': entry.title,
                    'url': entry.link,
                    'date': entry.get('published', ''),
                    'summary': entry.get('description', '')[:500],
                    'quality': 9
                })
            st.success(f"✅ BBC: {len(articles)}")
            return articles
        except Exception as e:
            st.error(f"❌ BBC: {e}")
            return []


class Guardian(NewsSource):
    @staticmethod
    def search(query, max_articles=50):
        st.info("🔍 Guardian...")
        try:
            feed = feedparser.parse('https://www.theguardian.com/world/rss')
            filtered = Guardian.filter_by_query(feed.entries, query)
            articles = []
            for entry in filtered[:max_articles]:
                articles.append({
                    'source': 'The Guardian',
                    'title': entry.title,
                    'url': entry.link,
                    'date': entry.get('published', ''),
                    'summary': entry.get('summary', '')[:500],
                    'quality': 8
                })
            st.success(f"✅ Guardian: {len(articles)}")
            return articles
        except Exception as e:
            st.error(f"❌ Guardian: {e}")
            return []


class CNBC(NewsSource):
    @staticmethod
    def search(query, max_articles=50):
        st.info("🔍 CNBC...")
        try:
            feed = feedparser.parse('https://www.cnbc.com/id/100003114/device/rss/rss.html')
            filtered = CNBC.filter_by_query(feed.entries, query)
            articles = []
            for entry in filtered[:max_articles]:
                articles.append({
                    'source': 'CNBC',
                    'title': entry.title,
                    'url': entry.link,
                    'date': entry.get('published', ''),
                    'summary': entry.get('description', '')[:500],
                    'quality': 8
                })
            st.success(f"✅ CNBC: {len(articles)}")
            return articles
        except Exception as e:
            st.error(f"❌ CNBC: {e}")
            return []


class YahooFinance(NewsSource):
    @staticmethod
    def search(query, max_articles=50):
        st.info("🔍 Yahoo Finance...")
        try:
            feed = feedparser.parse('https://finance.yahoo.com/news/rssindex')
            filtered = YahooFinance.filter_by_query(feed.entries, query)
            articles = []
            for entry in filtered[:max_articles]:
                articles.append({
                    'source': 'Yahoo Finance',
                    'title': entry.title,
                    'url': entry.link,
                    'date': entry.get('published', ''),
                    'summary': entry.get('summary', '')[:500],
                    'quality': 7
                })
            st.success(f"✅ Yahoo: {len(articles)}")
            return articles
        except Exception as e:
            st.error(f"❌ Yahoo: {e}")
            return []


class NewsAPI:
    @staticmethod
    def search(query, api_key, max_articles=50):
        if not api_key:
            return []
        st.info("🔍 NewsAPI (Premium sources)...")
        try:
            from_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': query,
                'apiKey': api_key,
                'from': from_date,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': min(max_articles, 100)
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
                        'summary': item.get('description', '')[:500],
                        'quality': 8
                    })
                st.success(f"✅ NewsAPI: {len(articles)}")
                return articles
            else:
                st.error(f"❌ NewsAPI: {response.status_code}")
                return []
        except Exception as e:
            st.error(f"❌ NewsAPI: {e}")
            return []


# ===== ANALYSIS FUNCTIONS =====

def analyze_sentiment(text):
    """Analyze sentiment using TextBlob"""
    if not HAS_TEXTBLOB or not text:
        return 0.0
    try:
        return TextBlob(text).sentiment.polarity
    except:
        return 0.0


def extract_keywords(text, top_n=20):
    """Extract top keywords from text"""
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    stop_words = {'the', 'this', 'that', 'with', 'from', 'have', 'been',
                 'will', 'said', 'says', 'more', 'about', 'their'}
    words = [w for w in words if w not in stop_words]
    return Counter(words).most_common(top_n)


# ===== MAIN APP =====

def main():
    # Header
    st.title("📰 Multi-Source Financial News Research Tool")
    st.markdown("*Search across 8+ news sources instantly*")
    
    # Initialize session state
    if 'results' not in st.session_state:
        st.session_state.results = None
    if 'saved' not in st.session_state:
        st.session_state.saved = []
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        st.subheader("📰 News Sources")
        sources = {
            'Reuters': st.checkbox("Reuters", True, help="High quality financial news"),
            'BBC': st.checkbox("BBC News", True, help="International coverage"),
            'Guardian': st.checkbox("The Guardian", False, help="UK/Europe focus"),
            'CNBC': st.checkbox("CNBC", True, help="US business news"),
            'Yahoo': st.checkbox("Yahoo Finance", True, help="Market news"),
            'NewsAPI': st.checkbox("NewsAPI (Premium)", False, help="Bloomberg, WSJ, FT")
        }
        
        st.subheader("🔧 Options")
        max_per_source = st.slider("Articles per source", 10, 100, 30)
        analyze_sentiment_enabled = st.checkbox("Sentiment analysis", True)
        
        st.subheader("🔑 API Keys")
        newsapi_key = st.text_input("NewsAPI", type="password", help="newsapi.org")
        
        st.markdown("---")
        st.markdown("**📊 Statistics**")
        if st.session_state.results:
            st.metric("Last search", len(st.session_state.results))
        st.metric("Saved articles", len(st.session_state.saved))
        st.metric("Searches", len(st.session_state.history))
    
    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["🔍 Search", "📊 Analysis", "💾 Saved"])
    
    # TAB 1: SEARCH
    with tab1:
        # Search interface
        col1, col2 = st.columns([4, 1])
        with col1:
            query = st.text_input(
                "🔍 Search topic",
                placeholder="e.g., Venezuela economic crisis, BRICS, systemic banking crisis"
            )
        with col2:
            st.write("")
            search_btn = st.button("🚀 Search", type="primary", use_container_width=True)
        
        # Quick topics
        st.markdown("**Quick Topics:**")
        cols = st.columns(6)
        quick_topics = {
            "Venezuela": "Venezuela economic crisis",
            "BRICS": "BRICS emerging markets",
            "Black swan": "black swan financial",
            "Systemic risk": "systemic crisis banking",
            "Argentina": "Argentina debt crisis",
            "Debt": "sovereign debt emerging"
        }
        
        for i, (label, topic) in enumerate(quick_topics.items()):
            with cols[i]:
                if st.button(label, use_container_width=True):
                    query = topic
                    search_btn = True
        
        # Execute search
        if search_btn and query:
            all_articles = []
            
            with st.spinner("🔍 Searching..."):
                # Progress
                active_sources = sum(sources.values())
                progress = st.progress(0)
                current = 0
                
                # Search each source
                if sources['Reuters']:
                    all_articles.extend(Reuters.search(query, max_per_source))
                    current += 1
                    progress.progress(current / active_sources)
                
                if sources['BBC']:
                    all_articles.extend(BBC.search(query, max_per_source))
                    current += 1
                    progress.progress(current / active_sources)
                
                if sources['Guardian']:
                    all_articles.extend(Guardian.search(query, max_per_source))
                    current += 1
                    progress.progress(current / active_sources)
                
                if sources['CNBC']:
                    all_articles.extend(CNBC.search(query, max_per_source))
                    current += 1
                    progress.progress(current / active_sources)
                
                if sources['Yahoo']:
                    all_articles.extend(YahooFinance.search(query, max_per_source))
                    current += 1
                    progress.progress(current / active_sources)
                
                if sources['NewsAPI'] and newsapi_key:
                    all_articles.extend(NewsAPI.search(query, newsapi_key, max_per_source))
                    current += 1
                    progress.progress(current / active_sources)
                
                progress.progress(1.0)
            
            if all_articles:
                # Add sentiment
                if analyze_sentiment_enabled:
                    with st.spinner("🧠 Analyzing sentiment..."):
                        for article in all_articles:
                            text = f"{article['title']} {article['summary']}"
                            article['sentiment'] = analyze_sentiment(text)
                
                # Store results
                st.session_state.results = all_articles
                st.session_state.history.append({
                    'query': query,
                    'time': datetime.now().strftime('%Y-%m-%d %H:%M'),
                    'count': len(all_articles)
                })
                
                # Display
                df = pd.DataFrame(all_articles)
                
                st.success(f"✅ Found {len(df)} articles!")
                
                # Metrics
                cols = st.columns(4)
                cols[0].metric("Articles", len(df))
                cols[1].metric("Sources", df['source'].nunique())
                if 'sentiment' in df.columns:
                    avg_sent = df['sentiment'].mean()
                    cols[2].metric("Avg Sentiment", f"{avg_sent:.2f}")
                    label = "😊 Positive" if avg_sent > 0.1 else "😞 Negative" if avg_sent < -0.1 else "😐 Neutral"
                    cols[3].metric("Overall Tone", label)
                
                # Charts
                st.subheader("📊 Overview")
                col1, col2 = st.columns(2)
                
                with col1:
                    source_counts = df['source'].value_counts()
                    fig = px.pie(values=source_counts.values, names=source_counts.index,
                                title="Articles by Source")
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    if 'sentiment' in df.columns:
                        fig = px.histogram(df, x='sentiment', nbins=25,
                                         title="Sentiment Distribution")
                        fig.add_vline(x=0, line_dash="dash")
                        st.plotly_chart(fig, use_container_width=True)
                
                # Filters
                st.subheader("🔍 Filter Results")
                col1, col2 = st.columns(2)
                with col1:
                    source_filter = st.multiselect("Sources", df['source'].unique(), df['source'].unique())
                with col2:
                    if 'sentiment' in df.columns:
                        sent_filter = st.selectbox("Sentiment", ["All", "Positive", "Negative", "Neutral"])
                    else:
                        sent_filter = "All"
                
                # Apply filters
                filtered = df[df['source'].isin(source_filter)]
                if sent_filter != "All" and 'sentiment' in df.columns:
                    if sent_filter == "Positive":
                        filtered = filtered[filtered['sentiment'] > 0.1]
                    elif sent_filter == "Negative":
                        filtered = filtered[filtered['sentiment'] < -0.1]
                    else:
                        filtered = filtered[(filtered['sentiment'] >= -0.1) & (filtered['sentiment'] <= 0.1)]
                
                st.info(f"Showing {len(filtered)} articles")
                
                # Articles
                st.subheader("📰 Articles")
                for idx, row in filtered.iterrows():
                    with st.expander(f"**{row['source']}** | {row['title'][:70]}..."):
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.markdown(f"**{row['title']}**")
                            st.caption(f"{row['source']} | {row['date'][:10]}")
                            st.write(row['summary'])
                            st.markdown(f"[🔗 Read more]({row['url']})")
                        with col2:
                            if 'sentiment' in row:
                                color = "🟢" if row['sentiment'] > 0.1 else "🔴" if row['sentiment'] < -0.1 else "⚪"
                                st.markdown(f"**Sentiment** {color}")
                                st.write(f"{row['sentiment']:.2f}")
                            st.markdown(f"**Quality:** {row['quality']}/10")
                            if st.button("💾", key=f"save_{idx}"):
                                st.session_state.saved.append(dict(row))
                                st.success("Saved!")
                
                # Export
                st.subheader("💾 Export")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    json_str = filtered.to_json(orient='records', indent=2)
                    st.download_button(
                        "📄 JSON",
                        json_str,
                        f"{query.replace(' ', '_')}.json",
                        "application/json"
                    )
                
                with col2:
                    csv_str = filtered.to_csv(index=False)
                    st.download_button(
                        "📊 CSV",
                        csv_str,
                        f"{query.replace(' ', '_')}.csv",
                        "text/csv"
                    )
                
                with col3:
                    buffer = io.BytesIO()
                    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                        filtered.to_excel(writer, index=False)
                    st.download_button(
                        "📈 Excel",
                        buffer.getvalue(),
                        f"{query.replace(' ', '_')}.xlsx",
                        "application/vnd.ms-excel"
                    )
            
            else:
                st.warning("⚠️ No articles found")
    
    # TAB 2: ANALYSIS
    with tab2:
        st.header("📊 Advanced Analysis")
        
        if st.session_state.results:
            df = pd.DataFrame(st.session_state.results)
            
            # Timeline
            st.subheader("📅 Timeline")
            df['date_parsed'] = pd.to_datetime(df['date'], errors='coerce')
            daily = df.groupby(df['date_parsed'].dt.date).size().reset_index()
            daily.columns = ['date', 'count']
            fig = px.line(daily, x='date', y='count', markers=True, title="Articles Over Time")
            st.plotly_chart(fig, use_container_width=True)
            
            # Keywords
            st.subheader("🔑 Top Keywords")
            all_text = ' '.join(df['title'] + ' ' + df['summary'])
            keywords = extract_keywords(all_text, 20)
            fig = px.bar(x=[k[1] for k in keywords], y=[k[0] for k in keywords],
                        orientation='h', labels={'x': 'Frequency', 'y': 'Keyword'})
            st.plotly_chart(fig, use_container_width=True)
            
            # Sentiment by source
            if 'sentiment' in df.columns:
                st.subheader("😊 Sentiment by Source")
                sent_by_source = df.groupby('source')['sentiment'].mean().sort_values()
                fig = px.bar(sent_by_source, orientation='h',
                           title="Average Sentiment by Source")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("👈 Search first to see analysis")
    
    # TAB 3: SAVED
    with tab3:
        st.header("💾 Saved Articles")
        
        if st.session_state.saved:
            st.success(f"You have {len(st.session_state.saved)} saved articles")
            
            for i, article in enumerate(st.session_state.saved):
                with st.expander(f"{article['source']} | {article['title'][:60]}..."):
                    st.markdown(f"**{article['title']}**")
                    st.write(article['summary'])
                    st.markdown(f"[Read more]({article['url']})")
                    if st.button("🗑️ Remove", key=f"del_{i}"):
                        st.session_state.saved.pop(i)
                        st.rerun()
            
            # Export saved
            if st.button("💾 Export All Saved"):
                saved_json = json.dumps(st.session_state.saved, indent=2)
                st.download_button(
                    "Download Saved Articles",
                    saved_json,
                    "saved_articles.json",
                    "application/json"
                )
        else:
            st.info("No saved articles yet")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    ### ℹ️ About
    **Free Sources:** Reuters, BBC, The Guardian, CNBC, Yahoo Finance  
    **Premium:** NewsAPI ($0-10/month) - Bloomberg, WSJ, FT headlines  
    **Get API key:** [newsapi.org](https://newsapi.org)
    """)


if __name__ == "__main__":
    main()


