"""
LLM-Enhanced Financial Web Scraper
===================================

Combines:
1. FinBERT (financial sentiment) - for all articles
2. GPT-4/Claude agent (deep analysis) - for key articles
3. Statistical analysis - for patterns

Installation:
pip install transformers torch anthropic openai
"""

import json
import numpy as np
import pandas as pd
from datetime import datetime

# FinBERT for financial sentiment
try:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import torch
    HAS_FINBERT = True
except ImportError:
    print("⚠️ Install: pip install transformers torch")
    HAS_FINBERT = False

# LLM agents
try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    print("⚠️ Install: pip install anthropic")
    HAS_ANTHROPIC = False

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


# ============================================
# FINBERT ANALYZER
# ============================================

class FinBERTAnalyzer:
    """
    Financial sentiment analysis using FinBERT
    Much better than TextBlob for financial text
    """
    
    def __init__(self):
        if not HAS_FINBERT:
            raise ImportError("Install: pip install transformers torch")
        
        print("📊 Loading FinBERT model...")
        self.tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
        self.model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
        self.model.eval()
        print("✅ FinBERT ready")
    
    def analyze_text(self, text, max_length=512):
        """
        Analyze sentiment of text
        
        Returns:
            {
                'label': 'positive' | 'negative' | 'neutral',
                'scores': {'positive': 0.8, 'negative': 0.1, 'neutral': 0.1},
                'confidence': 0.8,
                'sentiment_score': 0.7  # Normalized -1 to 1
            }
        """
        if not text or len(text.strip()) == 0:
            return {
                'label': 'neutral',
                'scores': {'positive': 0.0, 'negative': 0.0, 'neutral': 1.0},
                'confidence': 0.0,
                'sentiment_score': 0.0
            }
        
        # Tokenize
        inputs = self.tokenizer(
            text, 
            return_tensors="pt", 
            truncation=True, 
            max_length=max_length,
            padding=True
        )
        
        # Get predictions
        with torch.no_grad():
            outputs = self.model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
        
        # Convert to scores
        scores = predictions[0].numpy()
        labels = ['positive', 'negative', 'neutral']
        
        # Calculate normalized sentiment score (-1 to 1)
        # positive - negative, scaled by confidence
        sentiment_score = (scores[0] - scores[1])
        
        result = {
            'label': labels[np.argmax(scores)],
            'scores': {
                'positive': float(scores[0]),
                'negative': float(scores[1]),
                'neutral': float(scores[2])
            },
            'confidence': float(np.max(scores)),
            'sentiment_score': float(sentiment_score)
        }
        
        return result
    
    def analyze_article(self, article):
        """
        Analyze full article (handles long text by chunking)
        """
        content = article.get('content', '') or article.get('summary', '')
        title = article.get('title', '')
        
        # Combine title and content (title has more weight)
        full_text = f"{title} {title} {content}"  # Title counted twice
        
        if len(full_text) < 100:
            return self.analyze_text(full_text)
        
        # For long articles, analyze in chunks and aggregate
        chunk_size = 800
        chunks = [full_text[i:i+chunk_size] for i in range(0, len(full_text), chunk_size)]
        
        # Analyze each chunk
        all_results = []
        for chunk in chunks[:10]:  # Max 10 chunks
            result = self.analyze_text(chunk)
            all_results.append(result)
        
        # Aggregate results
        avg_scores = {
            'positive': np.mean([r['scores']['positive'] for r in all_results]),
            'negative': np.mean([r['scores']['negative'] for r in all_results]),
            'neutral': np.mean([r['scores']['neutral'] for r in all_results])
        }
        
        avg_sentiment = np.mean([r['sentiment_score'] for r in all_results])
        
        final_label = max(avg_scores.items(), key=lambda x: x[1])[0]
        
        return {
            'label': final_label,
            'scores': avg_scores,
            'confidence': max(avg_scores.values()),
            'sentiment_score': float(avg_sentiment),
            'chunks_analyzed': len(all_results)
        }


# ============================================
# LLM AGENT (DEEP ANALYSIS)
# ============================================

class FinancialLLMAgent:
    """
    Deep analysis using Claude or GPT-4
    Use for key articles (10-20) not all articles
    """
    
    def __init__(self, provider='anthropic', api_key=None):
        """
        Initialize LLM agent
        
        Args:
            provider: 'anthropic' or 'openai'
            api_key: Your API key
        """
        self.provider = provider
        
        if provider == 'anthropic':
            if not HAS_ANTHROPIC:
                raise ImportError("Install: pip install anthropic")
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = "claude-3-5-sonnet-20241022"
        elif provider == 'openai':
            if not HAS_OPENAI:
                raise ImportError("Install: pip install openai")
            self.client = openai.OpenAI(api_key=api_key)
            self.model = "gpt-4-turbo-preview"
        else:
            raise ValueError("Provider must be 'anthropic' or 'openai'")
        
        print(f"✅ LLM Agent ready ({provider})")
    
    def analyze_article(self, article, research_focus=None):
        """
        Deep analysis of article
        
        Args:
            article: Article dict with title, content, etc.
            research_focus: Optional specific research questions
        
        Returns:
            Structured analysis dict
        """
        
        focus_prompt = ""
        if research_focus:
            focus_prompt = f"\nResearch Focus: {research_focus}"
        
        prompt = f"""You are an expert financial economist specializing in emerging markets, systemic crises, and black swan events.

Analyze this article:

**Title:** {article.get('title', 'N/A')}
**Date:** {article.get('date', 'N/A')}
**Source:** Financial Times

**Content:**
{article.get('content', 'N/A')[:4000]}  

{focus_prompt}

Provide a structured analysis in JSON format with these fields:

{{
  "sentiment_analysis": {{
    "overall_sentiment": <number from -1 (very negative) to 1 (very positive)>,
    "confidence": <0 to 1>,
    "reasoning": "<brief explanation>",
    "by_aspect": {{
      "economic_policy": <-1 to 1>,
      "market_impact": <-1 to 1>,
      "social_impact": <-1 to 1>,
      "political_stability": <-1 to 1>
    }}
  }},
  "entity_extraction": {{
    "key_actors": ["list of organizations, governments, individuals"],
    "economic_indicators": ["GDP growth: -5%", "inflation: 50%", etc.],
    "locations": ["countries/regions mentioned"],
    "time_periods": ["when events occurred"]
  }},
  "thematic_analysis": {{
    "main_themes": ["3-5 main themes"],
    "causal_chains": [
      {{"cause": "...", "effect": "..."}}
    ],
    "comparisons": ["similar crisis: ...", "different from: ..."]
  }},
  "framing_analysis": {{
    "narrative_frame": "crisis/opportunity/reform/inevitable/etc",
    "perspective": "whose viewpoint dominates",
    "proposed_solutions": ["list of solutions mentioned"],
    "blame_attribution": "who/what is blamed"
  }},
  "research_relevance": {{
    "black_swan_indicators": ["unexpected", "high impact", etc.],
    "systemic_risk_factors": ["contagion risk", "interconnectedness"],
    "emerging_market_patterns": ["common EM issues"],
    "key_quotes": ["2-3 most important quotes from article"]
  }}
}}

Return ONLY valid JSON, no additional text.
"""
        
        try:
            if self.provider == 'anthropic':
                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=3000,
                    temperature=0.3,
                    messages=[{"role": "user", "content": prompt}]
                )
                response_text = message.content[0].text
            
            elif self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    max_tokens=3000
                )
                response_text = response.choices[0].message.content
            
            # Parse JSON
            # Remove markdown code blocks if present
            response_text = response_text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            analysis = json.loads(response_text.strip())
            
            return analysis
            
        except Exception as e:
            print(f"❌ LLM analysis error: {e}")
            return {
                'error': str(e),
                'raw_response': response_text if 'response_text' in locals() else None
            }


# ============================================
# HYBRID ANALYZER
# ============================================

class HybridFinancialAnalyzer:
    """
    Intelligent analyzer that uses:
    - FinBERT for all articles (fast, accurate)
    - LLM agent for key articles (deep, comprehensive)
    """
    
    def __init__(self, llm_provider='anthropic', llm_api_key=None):
        """
        Initialize hybrid analyzer
        
        Args:
            llm_provider: 'anthropic' or 'openai' (for deep analysis)
            llm_api_key: API key for LLM (optional, only needed for deep analysis)
        """
        print("🚀 Initializing Hybrid Financial Analyzer...")
        
        # Always use FinBERT (free, fast)
        if HAS_FINBERT:
            self.finbert = FinBERTAnalyzer()
        else:
            print("⚠️ FinBERT not available - install transformers and torch")
            self.finbert = None
        
        # Optional LLM agent (for deep analysis)
        if llm_api_key and (HAS_ANTHROPIC or HAS_OPENAI):
            self.llm_agent = FinancialLLMAgent(llm_provider, llm_api_key)
        else:
            self.llm_agent = None
            print("ℹ️  LLM agent not initialized (no API key or library missing)")
        
        print("✅ Hybrid analyzer ready")
    
    def analyze_bulk(self, articles, progress_callback=None):
        """
        Analyze many articles quickly with FinBERT
        
        Args:
            articles: List of article dicts
            progress_callback: Optional function(current, total)
        
        Returns:
            Articles with added 'finbert_analysis' field
        """
        print(f"\n📊 Analyzing {len(articles)} articles with FinBERT...")
        
        if not self.finbert:
            print("❌ FinBERT not available")
            return articles
        
        results = []
        for i, article in enumerate(articles, 1):
            # Analyze with FinBERT
            sentiment = self.finbert.analyze_article(article)
            
            # Add to article
            article['finbert_analysis'] = sentiment
            results.append(article)
            
            if progress_callback:
                progress_callback(i, len(articles))
            
            if i % 10 == 0:
                print(f"   Progress: {i}/{len(articles)}")
        
        print(f"✅ FinBERT analysis complete")
        
        # Calculate statistics
        sentiments = [a['finbert_analysis']['sentiment_score'] for a in results]
        print(f"\n📈 Bulk Analysis Results:")
        print(f"   Average sentiment: {np.mean(sentiments):.3f}")
        print(f"   Positive articles: {sum(1 for s in sentiments if s > 0.1)}")
        print(f"   Negative articles: {sum(1 for s in sentiments if s < -0.1)}")
        print(f"   Neutral articles: {sum(1 for s in sentiments if -0.1 <= s <= 0.1)}")
        
        return results
    
    def analyze_deep(self, articles, research_focus=None, max_articles=None):
        """
        Deep analysis of key articles using LLM agent
        
        Args:
            articles: List of articles (will select most important ones)
            research_focus: Research question/focus
            max_articles: Maximum articles to analyze (default: 10)
        
        Returns:
            Articles with added 'llm_analysis' field
        """
        if not self.llm_agent:
            print("❌ LLM agent not available (no API key)")
            return articles
        
        max_articles = max_articles or 10
        
        # Select most important articles if needed
        if len(articles) > max_articles:
            print(f"\n🔍 Selecting {max_articles} most important articles...")
            
            # Use FinBERT scores if available to select diverse articles
            if 'finbert_analysis' in articles[0]:
                # Select: most positive, most negative, and neutral
                sorted_by_sentiment = sorted(articles, 
                                            key=lambda x: x['finbert_analysis']['sentiment_score'])
                
                selected = []
                # Most negative
                selected.extend(sorted_by_sentiment[:max_articles//3])
                # Most positive
                selected.extend(sorted_by_sentiment[-max_articles//3:])
                # Middle (neutral/interesting)
                mid_start = len(sorted_by_sentiment)//2 - max_articles//6
                selected.extend(sorted_by_sentiment[mid_start:mid_start + max_articles//3])
                
                articles = selected[:max_articles]
            else:
                # Just take first N
                articles = articles[:max_articles]
        
        print(f"\n🤖 Deep LLM analysis of {len(articles)} articles...")
        print(f"   (Cost estimate: ${len(articles) * 0.15:.2f})")
        
        results = []
        for i, article in enumerate(articles, 1):
            print(f"\n[{i}/{len(articles)}] Analyzing: {article.get('title', 'Unknown')[:60]}...")
            
            # Deep analysis
            analysis = self.llm_agent.analyze_article(article, research_focus)
            
            # Add to article
            article['llm_analysis'] = analysis
            results.append(article)
            
            if 'error' not in analysis:
                print(f"   ✅ Complete")
                if 'sentiment_analysis' in analysis:
                    print(f"   Sentiment: {analysis['sentiment_analysis']['overall_sentiment']:.2f}")
                    print(f"   Main themes: {', '.join(analysis['thematic_analysis']['main_themes'][:3])}")
            else:
                print(f"   ❌ Error: {analysis['error']}")
        
        print(f"\n✅ Deep analysis complete")
        return results
    
    def generate_comparative_report(self, articles, save_to='llm_analysis_report.json'):
        """
        Generate comprehensive report comparing LLM insights
        """
        if not articles or 'llm_analysis' not in articles[0]:
            print("❌ No LLM analysis available")
            return None
        
        print("\n📊 Generating comparative report...")
        
        # Aggregate insights
        all_themes = []
        all_actors = []
        sentiment_scores = []
        frames = []
        
        for article in articles:
            analysis = article.get('llm_analysis', {})
            
            if 'thematic_analysis' in analysis:
                all_themes.extend(analysis['thematic_analysis'].get('main_themes', []))
            
            if 'entity_extraction' in analysis:
                all_actors.extend(analysis['entity_extraction'].get('key_actors', []))
            
            if 'sentiment_analysis' in analysis:
                sentiment_scores.append(analysis['sentiment_analysis'].get('overall_sentiment', 0))
            
            if 'framing_analysis' in analysis:
                frames.append(analysis['framing_analysis'].get('narrative_frame', 'unknown'))
        
        # Compile report
        from collections import Counter
        
        report = {
            'summary': {
                'articles_analyzed': len(articles),
                'avg_llm_sentiment': float(np.mean(sentiment_scores)) if sentiment_scores else None,
                'sentiment_range': [float(min(sentiment_scores)), float(max(sentiment_scores))] if sentiment_scores else None
            },
            'thematic_patterns': Counter(all_themes).most_common(15),
            'key_actors': Counter(all_actors).most_common(20),
            'narrative_frames': Counter(frames).most_common(10),
            'articles': [
                {
                    'title': a['title'],
                    'url': a['url'],
                    'llm_sentiment': a['llm_analysis'].get('sentiment_analysis', {}).get('overall_sentiment'),
                    'main_theme': a['llm_analysis'].get('thematic_analysis', {}).get('main_themes', [''])[0] if a['llm_analysis'].get('thematic_analysis') else None
                }
                for a in articles
            ]
        }
        
        # Save
        with open(save_to, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"✅ Report saved: {save_to}")
        
        # Print summary
        print(f"\n{'='*60}")
        print("📋 LLM ANALYSIS SUMMARY")
        print(f"{'='*60}")
        print(f"Articles: {report['summary']['articles_analyzed']}")
        print(f"Avg sentiment: {report['summary']['avg_llm_sentiment']:.3f}")
        print(f"\nTop themes:")
        for theme, count in report['thematic_patterns'][:10]:
            print(f"  • {theme}: {count}")
        print(f"\nTop actors:")
        for actor, count in report['key_actors'][:10]:
            print(f"  • {actor}: {count}")
        
        return report


# ============================================
# USAGE EXAMPLE
# ============================================

def analyze_ft_research_with_llm():
    """
    Complete workflow with LLM enhancement
    """
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║   LLM-Enhanced Financial Research                         ║
    ║   FinBERT + GPT-4/Claude                                 ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Load your scraped articles
    # (Assuming you have articles from previous scraping)
    try:
        with open('financial_crisis_research/black_swan_dataset.json') as f:
            articles = json.load(f)
        print(f"✅ Loaded {len(articles)} articles")
    except:
        print("❌ No articles found - run scraper first")
        return
    
    # Initialize analyzer
    # Option 1: With LLM (requires API key)
    api_key = input("Enter Claude API key (or press Enter to skip deep analysis): ").strip()
    
    if api_key:
        analyzer = HybridFinancialAnalyzer(
            llm_provider='anthropic',
            llm_api_key=api_key
        )
    else:
        # Option 2: FinBERT only (no API key needed)
        analyzer = HybridFinancialAnalyzer()
    
    # Phase 1: Bulk analysis with FinBERT (all articles)
    articles = analyzer.analyze_bulk(articles)
    
    # Save FinBERT results
    with open('finbert_analysis.json', 'w') as f:
        json.dump(articles, f, indent=2)
    
    # Phase 2: Deep analysis with LLM (key articles only)
    if api_key:
        deep_articles = analyzer.analyze_deep(
            articles, 
            research_focus="Focus on black swan indicators and systemic risk factors",
            max_articles=10
        )
        
        # Save LLM results
        with open('llm_deep_analysis.json', 'w') as f:
            json.dump(deep_articles, f, indent=2)
        
        # Generate report
        analyzer.generate_comparative_report(deep_articles)


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║   LLM-Enhanced Financial Web Scraper                      ║
    ╚═══════════════════════════════════════════════════════════╝
    
    🎯 TWO-TIER ANALYSIS:
    
    Tier 1: FinBERT (Free, Fast)
      • Analyzes ALL articles
      • Financial-specific sentiment
      • 10x better than TextBlob
      • No API costs
    
    Tier 2: LLM Agent (Deep, Expensive)
      • Analyzes 10-15 KEY articles
      • Multi-dimensional analysis
      • Entity extraction
      • Causal relationships
      • Research insights
      • ~$0.10-0.50 per article
    
    📦 INSTALLATION:
    
    pip install transformers torch anthropic
    
    🚀 USAGE:
    
    >>> analyze_ft_research_with_llm()
    
    Outputs:
      • finbert_analysis.json - All articles with financial sentiment
      • llm_deep_analysis.json - Key articles with deep analysis
      • llm_analysis_report.json - Comparative insights
    """)
    
    # Uncomment to run:
    analyze_ft_research_with_llm()