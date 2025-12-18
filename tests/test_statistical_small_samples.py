import os
import sys
# Ensure project root on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import sys
import types
from aiCode.webScraping.newFScrape import StatisticalAnalyzer

# Provide a tiny fake textblob for tests (avoid adding heavy dependency)
fake_textblob = types.ModuleType('textblob')
class FakeTextBlob:
    def __init__(self, text):
        self.sentiment = types.SimpleNamespace(polarity=0.0)
fake_textblob.TextBlob = FakeTextBlob
sys.modules['textblob'] = fake_textblob


def test_small_sample_correlations_and_anomalies():
    analyzer = StatisticalAnalyzer()
    articles = [
        {'title': 'Only', 'url': 'u1', 'date': '2025-01-01', 'content': 'x', 'word_count': 100}
    ]

    analyzer.load_data(articles)

    corr = analyzer.correlation_analysis()
    assert corr['sentiment_vs_length'] is None
    assert corr['sentiment_vs_time'] is None

    anomalies = analyzer.detect_anomalies()
    # With single sample, no anomalies should be returned (empty dataframe)
    assert len(anomalies) == 0


def test_comparative_small_groups_skips_ttest():
    analyzer = StatisticalAnalyzer()
    articles = [
        {'title': 'A1', 'url': 'u1', 'date': '2025-01-01', 'content': 'x', 'word_count': 100, 'search_query': 'g1'},
        {'title': 'B1', 'url': 'u2', 'date': '2025-01-02', 'content': 'y', 'word_count': 150, 'search_query': 'g2'},
    ]

    analyzer.load_data(articles)
    res = analyzer.comparative_analysis('search_query')

    # Statistical test should be skipped (not enough samples per group)
    assert res['statistical_test']['t_statistic'] is None
    assert res['statistical_test']['p_value'] is None
    assert res['statistical_test']['significant'] is None
