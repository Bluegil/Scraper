"""
Hybrid Research Tool: Statistical Analysis + Deep Dive
======================================================

Phase 1: Collect many articles (objective sampling)
Phase 2: Statistical analysis (NO ML required)
Phase 3: Identify key articles for deep reading
Phase 4: Optional ML for discovery

Installation:
pip install selenium beautifulsoup4 pandas matplotlib seaborn textblob scipy
"""

import pandas as pd
import numpy as np
from scipy import stats
from datetime import datetime
import json
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re

# Import the scraper from previous artifact
# (Assuming FTResearchScraper and DataStorage classes are available)


class StatisticalAnalyzer:
    """
    Statistical analysis without machine learning
    """
    
    def __init__(self):
        self.df = None
        self.results = {}
    
    def load_data(self, articles):
        """Load articles into pandas DataFrame"""
        # Convert to DataFrame
        self.df = pd.DataFrame(articles)
        
        # Parse dates
        self.df['date'] = pd.to_datetime(self.df['date'], errors='coerce')
        
        # Add time features
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['week'] = self.df['date'].dt.isocalendar().week
        
        # Calculate sentiment
        from textblob import TextBlob
        sentiments = []
        for content in self.df['content'].fillna(''):
            if content:
                blob = TextBlob(content)
                sentiments.append(blob.sentiment.polarity)
            else:
                sentiments.append(0)
        
        self.df['sentiment'] = sentiments
        
        print(f"✅ Loaded {len(self.df)} articles")
        return self.df
    
    def descriptive_statistics(self):
        """Basic descriptive statistics"""
        print("\n" + "="*60)
        print("📊 DESCRIPTIVE STATISTICS")
        print("="*60)
        
        results = {
            'total_articles': len(self.df),
            'date_range': {
                'start': self.df['date'].min().strftime('%Y-%m-%d') if pd.notna(self.df['date'].min()) else None,
                'end': self.df['date'].max().strftime('%Y-%m-%d') if pd.notna(self.df['date'].max()) else None
            },
            'word_count': {
                'mean': float(self.df['word_count'].mean()),
                'median': float(self.df['word_count'].median()),
                'min': int(self.df['word_count'].min()),
                'max': int(self.df['word_count'].max())
            },
            'sentiment': {
                'mean': float(self.df['sentiment'].mean()),
                'median': float(self.df['sentiment'].median()),
                'std': float(self.df['sentiment'].std()),
                'positive_pct': float((self.df['sentiment'] > 0.1).sum() / len(self.df) * 100),
                'negative_pct': float((self.df['sentiment'] < -0.1).sum() / len(self.df) * 100),
                'neutral_pct': float(((self.df['sentiment'] >= -0.1) & (self.df['sentiment'] <= 0.1)).sum() / len(self.df) * 100)
            }
        }
        
        print(f"\nTotal articles: {results['total_articles']}")
        print(f"Date range: {results['date_range']['start']} to {results['date_range']['end']}")
        print(f"\nWord count: {results['word_count']['mean']:.0f} avg, {results['word_count']['median']:.0f} median")
        print(f"\nSentiment: {results['sentiment']['mean']:.3f} avg (±{results['sentiment']['std']:.3f})")
        print(f"  Positive: {results['sentiment']['positive_pct']:.1f}%")
        print(f"  Negative: {results['sentiment']['negative_pct']:.1f}%")
        print(f"  Neutral: {results['sentiment']['neutral_pct']:.1f}%")
        
        self.results['descriptive'] = results
        return results
    
    def temporal_analysis(self):
        """Analyze trends over time"""
        print("\n" + "="*60)
        print("📅 TEMPORAL ANALYSIS")
        print("="*60)
        
        # Monthly trends
        monthly = self.df.groupby('month').agg({
            'sentiment': ['mean', 'count'],
            'word_count': 'mean'
        }).round(3)
        
        # Weekly volume
        weekly = self.df.groupby(self.df['date'].dt.to_period('W')).size()
        
        # Detect sentiment shifts
        monthly_sentiment = self.df.groupby(self.df['date'].dt.to_period('M'))['sentiment'].mean()
        
        # Convert monthly.to_dict() keys to strings so JSON serialisation won't fail
        monthly_patterns_raw = monthly.to_dict()
        monthly_patterns = {str(k): v for k, v in monthly_patterns_raw.items()}

        results = {
            'peak_coverage_week': str(weekly.idxmax()) if len(weekly) > 0 else None,
            'peak_articles': int(weekly.max()) if len(weekly) > 0 else 0,
            'sentiment_trend': 'increasing' if monthly_sentiment.iloc[-1] > monthly_sentiment.iloc[0] else 'decreasing' if len(monthly_sentiment) > 1 else None,
            'monthly_patterns': monthly_patterns
        }
        
        print(f"\nPeak coverage: {results['peak_coverage_week']} ({results['peak_articles']} articles)")
        print(f"Sentiment trend: {results['sentiment_trend']}")
        print("\nMonthly breakdown:")
        print(monthly)
        
        self.results['temporal'] = results
        return results
    
    def keyword_analysis(self, top_n=30):
        """Extract and analyze keywords"""
        print("\n" + "="*60)
        print("🔑 KEYWORD ANALYSIS")
        print("="*60)
        
        # Combine all text
        all_text = ' '.join(self.df['content'].fillna(''))
        
        # Extract words
        words = re.findall(r'\b[a-z]{4,}\b', all_text.lower())
        
        # Stop words
        stop_words = {'the', 'this', 'that', 'with', 'from', 'have', 'been',
                     'they', 'will', 'their', 'what', 'about', 'which', 'when',
                     'make', 'like', 'time', 'just', 'know', 'take', 'into',
                     'year', 'your', 'good', 'some', 'could', 'them', 'than',
                     'other', 'then', 'been', 'many', 'must', 'very', 'should'}
        
        words = [w for w in words if w not in stop_words]
        
        # Count
        word_counts = Counter(words)
        top_keywords = word_counts.most_common(top_n)
        
        # Calculate keyword sentiment correlation
        keyword_sentiment = {}
        for word, count in top_keywords[:15]:
            articles_with_word = self.df[self.df['content'].str.contains(word, case=False, na=False)]
            if len(articles_with_word) > 2:
                keyword_sentiment[word] = {
                    'count': count,
                    'avg_sentiment': float(articles_with_word['sentiment'].mean()),
                    'appears_in': len(articles_with_word)
                }
        
        print("\nTop keywords:")
        for i, (word, count) in enumerate(top_keywords[:20], 1):
            sentiment_info = f" (sentiment: {keyword_sentiment[word]['avg_sentiment']:.2f})" if word in keyword_sentiment else ""
            print(f"  {i:2}. {word:20} {count:4} occurrences{sentiment_info}")
        
        results = {
            'top_keywords': [{'word': w, 'count': c} for w, c in top_keywords],
            'keyword_sentiment': keyword_sentiment
        }
        
        self.results['keywords'] = results
        return results
    
    def comparative_analysis(self, group_by='search_query'):
        """Compare different topics/groups"""
        print("\n" + "="*60)
        print("🔬 COMPARATIVE ANALYSIS")
        print("="*60)
        
        if group_by not in self.df.columns:
            print(f"⚠️ Column '{group_by}' not found")
            return None

        # Ensure groups have sufficient data for meaningful statistics
        group_counts = self.df[group_by].value_counts()
        if group_counts.min() < 2 or len(group_counts) < 2:
            print(f"⚠️ Not enough data across groups to perform comparative statistical tests; returning basic group summaries")
        
        # Group statistics
        comparison = self.df.groupby(group_by).agg({
            'sentiment': ['mean', 'std', 'count'],
            'word_count': 'mean'
        }).round(3)
        
        print(f"\nComparison by {group_by}:")
        print(comparison)
        
        # Statistical significance tests
        groups = self.df[group_by].unique()
        # Only perform t-tests when there are at least two groups and each has >=2 samples
        group_counts = self.df[group_by].value_counts()
        do_tests = len(group_counts) >= 2 and group_counts.min() >= 2
        t_stat = None
        p_value = None
        if len(groups) >= 2 and do_tests:
            print("\n📈 Statistical Significance Tests:")
            
            # Compare first two groups
            group1 = self.df[self.df[group_by] == groups[0]]['sentiment']
            group2 = self.df[self.df[group_by] == groups[1]]['sentiment']
            
            # T-test
            t_stat, p_value = stats.ttest_ind(group1, group2)
            
            print(f"\nComparing '{groups[0]}' vs '{groups[1]}':")
            print(f"  Mean sentiment: {group1.mean():.3f} vs {group2.mean():.3f}")
            if t_stat is not None:
                print(f"  T-statistic: {t_stat:.3f}")
            if p_value is not None:
                print(f"  P-value: {p_value:.4f}")
                if p_value < 0.05:
                    print(f"  ✅ Statistically significant difference (p<0.05)")
                else:
                    print(f"  ⚠️ No significant difference (p>0.05)")
        else:
            if len(groups) >= 2:
                print("\n⚠️ Not enough samples in each group to perform t-test; skipping statistical test")
            else:
                print("\n⚠️ Not enough groups to perform comparative statistical tests")
        
        # Convert comparison.to_dict() keys to strings for JSON safety
        comparison_raw = comparison.to_dict()
        comparison_table = {str(k): v for k, v in comparison_raw.items()}

        results = {
            'comparison_table': comparison_table,
            'statistical_test': {
                'groups_compared': [str(groups[0]), str(groups[1])] if len(groups) >= 2 else None,
                't_statistic': float(t_stat) if do_tests and t_stat is not None else None,
                'p_value': float(p_value) if do_tests and p_value is not None else None,
                'significant': (p_value < 0.05) if do_tests and p_value is not None else None
            }
        }
        
        self.results['comparative'] = results
        return results
    
    def correlation_analysis(self):
        """Find correlations"""
        print("\n" + "="*60)
        print("📊 CORRELATION ANALYSIS")
        print("="*60)
        
        # Sentiment vs word count
        # Guard against tiny samples which can trigger numpy runtime warnings
        valid_pairs = self.df[['sentiment', 'word_count']].dropna()
        if len(valid_pairs) < 2:
            corr_length = None
            print("\nSentiment vs Word Count: not enough data to compute correlation")
        else:
            corr_length = valid_pairs['sentiment'].corr(valid_pairs['word_count'])
            print(f"\nSentiment vs Word Count: r={corr_length:.3f}")
            if abs(corr_length) > 0.3:
                print(f"  {'Strong' if abs(corr_length) > 0.5 else 'Moderate'} {'positive' if corr_length > 0 else 'negative'} correlation")
            else:
                print(f"  Weak correlation")

        # Sentiment over time
        corr_time = None
        if 'date' in self.df.columns:
            df_with_dates = self.df.dropna(subset=['date'])
            if len(df_with_dates) > 1:
                df_with_dates = df_with_dates.sort_values('date')
                df_with_dates['days_since_start'] = (df_with_dates['date'] - df_with_dates['date'].min()).dt.days
                corr_time = df_with_dates['sentiment'].corr(df_with_dates['days_since_start'])
                if corr_time is not None:
                    print(f"Sentiment vs Time: r={corr_time:.3f}")
                    if abs(corr_time) > 0.3:
                        print(f"  Sentiment is {'improving' if corr_time > 0 else 'declining'} over time")
            else:
                print("Sentiment vs Time: not enough dated articles to compute correlation")

        results = {
            'sentiment_vs_length': float(corr_length) if corr_length is not None and not pd.isna(corr_length) else None,
            'sentiment_vs_time': float(corr_time) if corr_time is not None and not pd.isna(corr_time) else None
        }
        
        self.results['correlations'] = results
        return results
    
    def identify_key_articles(self):
        """Identify articles for deep reading"""
        print("\n" + "="*60)
        print("📑 KEY ARTICLES FOR DEEP READING")
        print("="*60)
        
        key_articles = {}
        
        # Most positive/negative
        most_positive = self.df.nlargest(3, 'sentiment')
        most_negative = self.df.nsmallest(3, 'sentiment')
        
        # Longest/shortest
        longest = self.df.nlargest(2, 'word_count')
        
        # Most recent
        recent = self.df.nlargest(3, 'date')
        
        print("\n🟢 Most Positive Articles:")
        for i, row in most_positive.iterrows():
            print(f"  • {row['title'][:70]}... (sentiment: {row['sentiment']:.2f})")
            key_articles[f"positive_{i}"] = {
                'title': row['title'],
                'url': row['url'],
                'sentiment': float(row['sentiment']),
                'reason': 'most_positive'
            }
        
        print("\n🔴 Most Negative Articles:")
        for i, row in most_negative.iterrows():
            print(f"  • {row['title'][:70]}... (sentiment: {row['sentiment']:.2f})")
            key_articles[f"negative_{i}"] = {
                'title': row['title'],
                'url': row['url'],
                'sentiment': float(row['sentiment']),
                'reason': 'most_negative'
            }
        
        print("\n📚 Longest Articles (in-depth):")
        for i, row in longest.iterrows():
            print(f"  • {row['title'][:70]}... ({row['word_count']} words)")
            key_articles[f"longest_{i}"] = {
                'title': row['title'],
                'url': row['url'],
                'word_count': int(row['word_count']),
                'reason': 'longest'
            }
        
        print("\n🆕 Most Recent Articles:")
        for i, row in recent.iterrows():
            print(f"  • {row['title'][:70]}... ({row['date'].strftime('%Y-%m-%d') if pd.notna(row['date']) else 'No date'})")
            key_articles[f"recent_{i}"] = {
                'title': row['title'],
                'url': row['url'],
                'date': row['date'].strftime('%Y-%m-%d') if pd.notna(row['date']) else None,
                'reason': 'most_recent'
            }
        
        self.results['key_articles'] = key_articles
        return key_articles
    
    def detect_anomalies(self):
        """Detect unusual articles"""
        print("\n" + "="*60)
        print("⚡ ANOMALY DETECTION")
        print("="*60)
        
        # Z-score for sentiment
        if len(self.df['sentiment'].dropna()) < 2:
            print("Not enough data to compute anomaly z-scores")
            anomalies = self.df.iloc[0:0]
        else:
            z_scores = np.abs(stats.zscore(self.df['sentiment']))
            anomalies = self.df[z_scores > 2]
        
        print(f"\nFound {len(anomalies)} anomalous articles (>2 std devs):")
        for i, row in anomalies.head(5).iterrows():
            print(f"  • {row['title'][:70]}... (sentiment: {row['sentiment']:.2f})")
        
        return anomalies
    
    def generate_comprehensive_report(self, save_to='statistical_analysis.json'):
        """Run all analyses and save report"""
        print("\n" + "="*70)
        print("🔬 COMPREHENSIVE STATISTICAL ANALYSIS")
        print("="*70)
        
        # Run all analyses
        self.descriptive_statistics()
        self.temporal_analysis()
        self.keyword_analysis()
        
        if 'search_query' in self.df.columns:
            self.comparative_analysis('search_query')
        
        self.correlation_analysis()
        self.identify_key_articles()
        self.detect_anomalies()
        
        # Save report
        with open(save_to, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        print(f"\n✅ Full report saved: {save_to}")
        
        return self.results
    
    def visualize_all(self, save_to='analysis_charts.png'):
        """Create comprehensive visualizations"""
        print("\n📊 Creating visualizations...")
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Sentiment over time
        if 'date' in self.df.columns:
            df_sorted = self.df.dropna(subset=['date']).sort_values('date')
            axes[0, 0].plot(df_sorted['date'], df_sorted['sentiment'], marker='o', alpha=0.6)
            axes[0, 0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
            axes[0, 0].set_title('Sentiment Over Time', fontweight='bold', fontsize=14)
            axes[0, 0].set_ylabel('Sentiment')
            axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Sentiment distribution
        axes[0, 1].hist(self.df['sentiment'], bins=30, color='steelblue', alpha=0.7, edgecolor='black')
        axes[0, 1].axvline(x=0, color='red', linestyle='--', alpha=0.5)
        axes[0, 1].set_title('Sentiment Distribution', fontweight='bold', fontsize=14)
        axes[0, 1].set_xlabel('Sentiment Score')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Articles by topic
        if 'search_query' in self.df.columns:
            topic_counts = self.df['search_query'].value_counts()
            axes[1, 0].barh(range(len(topic_counts)), topic_counts.values, color='coral', alpha=0.7)
            axes[1, 0].set_yticks(range(len(topic_counts)))
            axes[1, 0].set_yticklabels([t[:30] + '...' if len(t) > 30 else t for t in topic_counts.index], fontsize=9)
            axes[1, 0].set_title('Articles by Topic', fontweight='bold', fontsize=14)
            axes[1, 0].set_xlabel('Number of Articles')
            axes[1, 0].grid(True, alpha=0.3, axis='x')
        
        # 4. Sentiment by topic
        if 'search_query' in self.df.columns:
            topic_sentiment = self.df.groupby('search_query')['sentiment'].mean().sort_values()
            colors = ['red' if x < 0 else 'green' for x in topic_sentiment.values]
            axes[1, 1].barh(range(len(topic_sentiment)), topic_sentiment.values, color=colors, alpha=0.7)
            axes[1, 1].set_yticks(range(len(topic_sentiment)))
            axes[1, 1].set_yticklabels([t[:30] + '...' if len(t) > 30 else t for t in topic_sentiment.index], fontsize=9)
            axes[1, 1].axvline(x=0, color='black', linestyle='-', linewidth=0.8)
            axes[1, 1].set_title('Average Sentiment by Topic', fontweight='bold', fontsize=14)
            axes[1, 1].set_xlabel('Average Sentiment')
            axes[1, 1].grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig(save_to, dpi=300, bbox_inches='tight')
        print(f"✅ Visualizations saved: {save_to}")
        plt.close()


# ============================================
# COMPLETE RESEARCH WORKFLOW
# ============================================

def run_hybrid_research(
    email=None,
    password=None,
    topics=None,
    headless=False,
    use_profile=True,
    output_dir='hybrid_research_output',
    link_check=False,
    rate_limit=5,
    interactive=True,
    scraper_cls=None,
    storage_cls=None
):
    """
    Complete research workflow (refactored to be callable/testable):

    Parameters
    ----------
    email, password: str | None
        Credentials to log in (if interactive=True and missing, will prompt).
    topics: list[tuple(str, int)] | None
        List of (query, target_articles). If None, uses sensible defaults.
    headless, use_profile: bool
        Passed to the scraper constructor.
    output_dir: str
        Directory where outputs are saved.
    link_check: bool
        Whether to perform optional link validity checks in evaluation.
    rate_limit: int
        Passed to scraper.collect_dataset
    interactive: bool
        If True, prompts for credentials when missing.
    scraper_cls: class | None
        If provided, used to instantiate a scraper (useful for tests).
    storage_cls: class | None
        If provided, used to instantiate storage backend (useful for tests).

    Returns
    -------
    dict
        {'all_articles', 'eval_report', 'stat_report', 'deep_reading_list'}
    """

    import os
    import getpass
    from pathlib import Path

    # sensible defaults for topics
    if topics is None:
        topics = [
            ("black swan events financial", 40),
            ("systemic crisis banking", 40),
            ("BRICS emerging markets", 35),
            ("Venezuela economic crisis", 35),
        ]

    # Make sure output dir exists
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Instantiate scraper & storage (allow injection for testing)
    if scraper_cls is None:
        from aiCode.webScraping.adapter import FTResearchScraper as DefaultScraper
        scraper_cls = DefaultScraper

    if storage_cls is None:
        from aiCode.webScraping.adapter import DataStorage as DefaultStorage
        storage_cls = DefaultStorage

    scraper = scraper_cls(headless=headless, use_profile=use_profile)
    storage = storage_cls(base_dir=output_dir)

    # Credentials
    if (not email or not password) and interactive:
        if not email:
            try:
                email = input("Email: ")
            except Exception:
                email = None
        if not password:
            try:
                password = getpass.getpass("Password: ")
            except Exception:
                password = None

    if not email or not password:
        raise ValueError("email and password must be provided when running non-interactively or when login is required")

    all_articles = []

    try:
        if not scraper.login(email, password):
            print("❌ Login failed")
            return {'all_articles': [], 'eval_report': None, 'stat_report': None, 'deep_reading_list': []}

        for query, target in topics:
            print(f"\n{'='*70}")
            print(f"📚 COLLECTING: {query}")
            print(f"{'='*70}")

            dataset = scraper.collect_dataset(query, target_articles=target, rate_limit=rate_limit)

            if dataset:
                all_articles.extend(dataset)
                storage.save_all(dataset, query)

        print(f"\n{'='*70}")
        print(f"✅ DATA COLLECTION COMPLETE")
        print(f"Total articles collected: {len(all_articles)}")
        print(f"{'='*70}")

        # Run scrape evaluation (lightweight, no network checks by default)
        eval_report = None
        try:
            from scrape_evaluator import ScrapeEvaluator
            evaluator = ScrapeEvaluator()
            eval_report = evaluator.evaluate(all_articles, link_check=link_check)
            evaluator.save_report(eval_report, os.path.join(output_dir, 'evaluation.json'))
            print(f"\n🔍 Scrape evaluation saved: {os.path.join(output_dir, 'evaluation.json')}")
            print(f"Evaluation summary — total: {eval_report.get('total_articles')}, completeness: {eval_report.get('completeness_pct')}%, duplicate_urls: {eval_report.get('duplicate_urls_pct')}%")
        except Exception as e:
            print(f"⚠️ Scrape evaluation failed: {e}")

        # Statistical Analysis
        print(f"\n{'='*70}")
        print("📊 PHASE 2: STATISTICAL ANALYSIS")
        print(f"{'='*70}")

        analyzer = StatisticalAnalyzer()
        analyzer.load_data(all_articles)

        # Run comprehensive analysis
        stat_report = analyzer.generate_comprehensive_report(os.path.join(output_dir, 'statistical_report.json'))
        analyzer.visualize_all(os.path.join(output_dir, 'analysis_charts.png'))

        # Extract key articles for deep reading
        key_articles = stat_report['key_articles']

        deep_reading_list = []
        for key, article in key_articles.items():
            deep_reading_list.append({
                'title': article['title'],
                'url': article['url'],
                'reason': article['reason']
            })

        # Save reading list
        with open(os.path.join(output_dir, 'deep_reading_list.json'), 'w') as f:
            json.dump(deep_reading_list, f, indent=2)

        print(f"\n{'='*70}")
        print("🎉 RESEARCH COMPLETE!")
        print(f"{'='*70}")

        return {
            'all_articles': all_articles,
            'eval_report': eval_report,
            'stat_report': stat_report,
            'deep_reading_list': deep_reading_list
        }

    finally:
        try:
            scraper.close()
        except Exception:
            pass


def main(argv=None):
    """Command-line entrypoint for the Hybrid Research workflow.

    Example:
        python -m aiCode.webScraping.newFScrape --email you@example.com --password secret \
            --topic "BRICS emerging markets:35" --topic "banking crisis:40" --headless
    """

    import argparse
    import sys

    parser = argparse.ArgumentParser(
        prog='python -m aiCode.webScraping.newFScrape',
        description='Run the Hybrid Research workflow (scrape -> evaluate -> analyze -> reading list)'
    )

    parser.add_argument('--email', help='Login email (if omitted and --non-interactive not set, you will be prompted)')
    parser.add_argument('--password', help='Login password (if omitted and --non-interactive not set, you will be prompted)')
    parser.add_argument('--topic', action='append', default=[],
                        help='Search topic and optional target count in the form "query:target" or "query". Can be provided multiple times.')
    parser.add_argument('--headless', action='store_true', help='Run scraper in headless mode')
    parser.add_argument('--no-profile', dest='use_profile', action='store_false', help='Do not reuse browser profile')
    parser.add_argument('--output-dir', default='hybrid_research_output', help='Directory to save outputs')
    parser.add_argument('--link-check', action='store_true', help='Enable optional HTTP link checks during evaluation')
    parser.add_argument('--rate-limit', type=int, default=5, help='Rate limit passed to the scraper.collect_dataset')
    parser.add_argument('--non-interactive', dest='interactive', action='store_false', help='Do not prompt for missing credentials')
    parser.add_argument('-v', '--verbose', action='store_true')

    args = parser.parse_args(argv)

    # Parse topics
    topics = []
    for t in args.topic:
        if ':' in t:
            q, n = t.rsplit(':', 1)
            try:
                topics.append((q.strip(), int(n)))
            except ValueError:
                topics.append((t, 40))
        else:
            topics.append((t.strip(), 40))

    try:
        result = run_hybrid_research(
            email=args.email,
            password=args.password,
            topics=topics if topics else None,
            headless=args.headless,
            use_profile=args.use_profile if 'use_profile' in args else True,
            output_dir=args.output_dir,
            link_check=args.link_check,
            rate_limit=args.rate_limit,
            interactive=args.interactive
        )

        if args.verbose:
            print('\n=== RUN RESULT ===')
            print(json.dumps({k: (v if not isinstance(v, (list, dict)) else v) for k, v in result.items()}, indent=2, default=str))

        return result

    except Exception as e:
        print(f"❌ Error running workflow: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Run CLI
    main()