"""
Complete Integration: FT Scraper → LLM Analysis
================================================

This script connects:
1. finalScrape.py (collects articles)
2. llmEnhancedFinancialWebScraper.py (analyzes with FinBERT + LLM)

Usage:
    python integrated_pipeline.py

Installation:
    pip install transformers torch anthropic pandas
"""

import json
import os
import glob
from pathlib import Path


# ============================================
# METHOD 1: DIRECT IMPORT
# ============================================

def method1_direct_import():
    """
    Import the scraper and analyzer directly
    """
    
    print("="*70)
    print("METHOD 1: Direct Import")
    print("="*70)
    
    # Import from your scripts
    from finalScrape import FTResearchScraper, DataStorage
    from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
    
    # Step 1: Initialize scraper
    scraper = FTResearchScraper(headless=False, use_profile=True)
    storage = DataStorage(base_dir='integrated_research')
    
    try:
        # Step 2: Login and scrape
        email = input("Enter FT email: ")
        password = input("Enter FT password: ")
        
        if scraper.login(email, password):
            # Scrape one topic as example
            query = "Venezuela economic crisis"
            dataset = scraper.collect_dataset(query, target_articles=20, rate_limit=5)
            
            if dataset:
                # Save scraped data
                storage.save_all(dataset, query)
                
                # Step 3: Initialize LLM analyzer
                api_key = input("\nEnter Claude API key (or press Enter to skip deep analysis): ").strip()
                
                if api_key:
                    analyzer = HybridFinancialAnalyzer(
                        llm_provider='anthropic',
                        llm_api_key=api_key
                    )
                else:
                    analyzer = HybridFinancialAnalyzer()
                
                # Step 4: Analyze with FinBERT (all articles)
                print("\n📊 Running FinBERT analysis...")
                analyzed_articles = analyzer.analyze_bulk(dataset)
                
                # Save FinBERT results
                with open('integrated_research/finbert_results.json', 'w') as f:
                    json.dump(analyzed_articles, f, indent=2)
                
                # Step 5: Deep LLM analysis (key articles only)
                if api_key:
                    print("\n🤖 Running deep LLM analysis...")
                    deep_results = analyzer.analyze_deep(
                        analyzed_articles,
                        research_focus="Focus on black swan indicators and systemic risk",
                        max_articles=5
                    )
                    
                    # Save LLM results
                    with open('integrated_research/llm_results.json', 'w') as f:
                        json.dump(deep_results, f, indent=2)
                    
                    # Generate comparative report
                    analyzer.generate_comparative_report(deep_results, 
                                                        save_to='integrated_research/llm_report.json')
                
                print("\n✅ Pipeline complete!")
                print("📂 Results saved in: integrated_research/")
        
    finally:
        scraper.close()


# ============================================
# METHOD 2: LOAD FROM FILES
# ============================================

def method2_load_from_files():
    """
    Load already-scraped articles from JSON files
    Then analyze them with LLM
    """
    
    print("="*70)
    print("METHOD 2: Load from Existing Files")
    print("="*70)
    
    from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
    
    # Step 1: Find all scraped JSON files
    data_dir = 'financial_crisis_research'  # From finalScrape.py output
    
    if not os.path.exists(data_dir):
        print(f"❌ Directory not found: {data_dir}")
        print("   Run finalScrape.py first to collect articles")
        return
    
    # Find all dataset JSON files
    json_files = glob.glob(f"{data_dir}/*_dataset.json")
    
    if not json_files:
        print(f"❌ No dataset files found in {data_dir}")
        return
    
    print(f"✅ Found {len(json_files)} dataset files:")
    for f in json_files:
        print(f"   • {os.path.basename(f)}")
    
    # Step 2: Load all articles
    all_articles = []
    for json_file in json_files:
        print(f"\n📂 Loading: {os.path.basename(json_file)}")
        with open(json_file, 'r') as f:
            articles = json.load(f)
            all_articles.extend(articles)
            print(f"   Loaded {len(articles)} articles")
    
    print(f"\n✅ Total articles loaded: {len(all_articles)}")
    
    # Step 3: Initialize analyzer
    api_key = input("\nEnter Claude API key (or press Enter to skip LLM): ").strip()
    
    if api_key:
        analyzer = HybridFinancialAnalyzer(
            llm_provider='anthropic',
            llm_api_key=api_key
        )
    else:
        analyzer = HybridFinancialAnalyzer()
    
    # Step 4: Analyze with FinBERT
    print("\n📊 Running FinBERT analysis on all articles...")
    analyzed = analyzer.analyze_bulk(all_articles)
    
    # Save FinBERT results
    output_dir = 'llm_analysis_output'
    os.makedirs(output_dir, exist_ok=True)
    
    with open(f'{output_dir}/all_articles_finbert.json', 'w') as f:
        json.dump(analyzed, f, indent=2)
    print(f"✅ FinBERT results saved: {output_dir}/all_articles_finbert.json")
    
    # Step 5: Deep LLM analysis (optional)
    if api_key:
        print("\n🤖 Running deep LLM analysis on key articles...")
        
        # Select diverse articles for deep analysis
        deep_articles = analyzer.analyze_deep(
            analyzed,
            research_focus="Analyze for black swan indicators, systemic risk factors, and emerging market patterns",
            max_articles=15
        )
        
        # Save deep analysis
        with open(f'{output_dir}/deep_llm_analysis.json', 'w') as f:
            json.dump(deep_articles, f, indent=2)
        
        # Generate comparative report
        report = analyzer.generate_comparative_report(
            deep_articles,
            save_to=f'{output_dir}/comparative_report.json'
        )
        
        print(f"\n✅ Deep analysis complete!")
        print(f"📂 Results in: {output_dir}/")
    
    print("\n🎉 Analysis pipeline complete!")


# ============================================
# METHOD 3: TOPIC-BY-TOPIC ANALYSIS
# ============================================

def method3_topic_by_topic():
    """
    Analyze each topic separately for comparative insights
    """
    
    print("="*70)
    print("METHOD 3: Topic-by-Topic Analysis")
    print("="*70)
    
    from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
    import pandas as pd
    
    data_dir = 'financial_crisis_research'
    
    if not os.path.exists(data_dir):
        print(f"❌ Directory not found: {data_dir}")
        return
    
    # Topics to analyze
    topics = [
        "black_swan_events_financial",
        "systemic_crisis_banking",
        "BRICS_emerging_markets_success",
        "Venezuela_economic_crisis",
        "South_America_debt_crisis",
        "emerging_market_failures"
    ]
    
    # Initialize analyzer
    api_key = input("Enter Claude API key (or press Enter for FinBERT only): ").strip()
    
    if api_key:
        analyzer = HybridFinancialAnalyzer('anthropic', api_key)
    else:
        analyzer = HybridFinancialAnalyzer()
    
    # Results storage
    all_results = {}
    
    # Analyze each topic
    for topic in topics:
        json_file = f"{data_dir}/{topic}_dataset.json"
        
        if not os.path.exists(json_file):
            print(f"⚠️ Skipping {topic} (file not found)")
            continue
        
        print(f"\n{'='*70}")
        print(f"📊 ANALYZING: {topic}")
        print(f"{'='*70}")
        
        # Load articles
        with open(json_file, 'r') as f:
            articles = json.load(f)
        
        print(f"Loaded {len(articles)} articles")
        
        # FinBERT analysis
        analyzed = analyzer.analyze_bulk(articles)
        
        # Calculate statistics
        sentiments = [a['finbert_analysis']['sentiment_score'] for a in analyzed]
        
        all_results[topic] = {
            'count': len(analyzed),
            'avg_sentiment': sum(sentiments) / len(sentiments),
            'positive': sum(1 for s in sentiments if s > 0.1),
            'negative': sum(1 for s in sentiments if s < -0.1),
            'neutral': sum(1 for s in sentiments if -0.1 <= s <= 0.1)
        }
        
        # Save topic results
        output_dir = 'topic_analysis'
        os.makedirs(output_dir, exist_ok=True)
        
        with open(f'{output_dir}/{topic}_finbert.json', 'w') as f:
            json.dump(analyzed, f, indent=2)
        
        print(f"✅ Saved: {output_dir}/{topic}_finbert.json")
        
        # Optional: Deep LLM analysis for this topic
        if api_key:
            print(f"🤖 Running LLM analysis for {topic}...")
            deep = analyzer.analyze_deep(analyzed, max_articles=3)
            
            with open(f'{output_dir}/{topic}_llm.json', 'w') as f:
                json.dump(deep, f, indent=2)
    
    # Generate comparative report
    print(f"\n{'='*70}")
    print("📊 COMPARATIVE ANALYSIS")
    print(f"{'='*70}")
    
    df = pd.DataFrame(all_results).T
    print("\n", df)
    
    # Save comparison
    df.to_csv('topic_analysis/comparison.csv')
    print("\n✅ Comparison saved: topic_analysis/comparison.csv")
    
    # Print insights
    print(f"\n{'='*70}")
    print("📋 KEY INSIGHTS")
    print(f"{'='*70}")
    
    most_negative = df['avg_sentiment'].idxmin()
    most_positive = df['avg_sentiment'].idxmax()
    
    print(f"Most negative topic: {most_negative}")
    print(f"  Avg sentiment: {df.loc[most_negative, 'avg_sentiment']:.3f}")
    
    print(f"\nMost positive topic: {most_positive}")
    print(f"  Avg sentiment: {df.loc[most_positive, 'avg_sentiment']:.3f}")
    
    print(f"\nTotal articles analyzed: {df['count'].sum()}")


# ============================================
# METHOD 4: SIMPLE ONE-LINER
# ============================================

def method4_simple():
    """
    Simplest possible integration - one function call
    """
    
    print("="*70)
    print("METHOD 4: Simple One-Liner")
    print("="*70)
    
    # Just load and analyze
    from llmEnhancedFinancialWebScraper import HybridFinancialAnalyzer
    import json
    
    # Load any scraped file
    file_path = input("Enter path to scraped JSON file: ").strip()
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    with open(file_path, 'r') as f:
        articles = json.load(f)
    
    print(f"✅ Loaded {len(articles)} articles")
    
    # Analyze (FinBERT only - no API key needed)
    analyzer = HybridFinancialAnalyzer()
    results = analyzer.analyze_bulk(articles)
    
    # Save
    output = file_path.replace('_dataset.json', '_finbert.json')
    with open(output, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"✅ Saved: {output}")


# ============================================
# MAIN MENU
# ============================================

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║   Integration: Scraper → LLM Analysis Pipeline            ║
    ╚═══════════════════════════════════════════════════════════╝
    
    Choose your integration method:
    
    1. Direct Import - Run scraper and analyzer together
    2. Load from Files - Analyze already-scraped articles
    3. Topic-by-Topic - Compare sentiment across topics
    4. Simple - Just analyze one file quickly
    
    📁 Expected file structure:
    
    financial_crisis_research/
    ├── black_swan_events_financial_dataset.json
    ├── systemic_crisis_banking_dataset.json
    ├── BRICS_emerging_markets_success_dataset.json
    ├── Venezuela_economic_crisis_dataset.json
    └── ... (more topic files)
    
    🎯 What each method does:
    
    Method 1: Runs scraper, then immediately analyzes
    Method 2: Loads ALL scraped files, analyzes together
    Method 3: Analyzes each topic separately, compares
    Method 4: Quick analysis of single file
    
    """)
    
    choice = input("Enter choice (1-4): ").strip()
    
    if choice == "1":
        method1_direct_import()
    elif choice == "2":
        method2_load_from_files()
    elif choice == "3":
        method3_topic_by_topic()
    elif choice == "4":
        method4_simple()
    else:
        print("❌ Invalid choice")


if __name__ == "__main__":
    main()
