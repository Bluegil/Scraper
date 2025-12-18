import sys
import os
import types
from datetime import datetime, timedelta, timezone

# ensure module import works
sys.path.insert(0, os.path.abspath('aiCode/webScraping'))
from scrape_evaluator import ScrapeEvaluator


def test_missing_fields_and_completeness():
    ev = ScrapeEvaluator()
    articles = [
        {'title': 'Good', 'url': 'u1', 'date': '2025-01-01', 'content': 'x', 'word_count': 120},
        {'title': '', 'url': 'u2', 'date': '', 'content': None, 'word_count': None},
        {'url': 'u3', 'date': '2025-01-02', 'content': 'y', 'word_count': 100},
    ]

    r = ev.evaluate(articles)
    assert r['total_articles'] == 3
    # missing fields count should reflect blanks or missing
    assert r['missing_fields']['title'] >= 1
    assert r['missing_fields']['content'] >= 1
    assert r['completeness_pct'] is not None


def test_duplicate_and_fuzzy_detection():
    ev = ScrapeEvaluator()
    articles = [
        {'title': 'Banking crisis deep dive', 'url': 'u1', 'date': '2025-01-01', 'content': 'a', 'word_count': 300},
        {'title': 'Banking crisis: deep dive', 'url': 'u2', 'date': '2025-01-02', 'content': 'b', 'word_count': 250},
        {'title': 'Unrelated', 'url': 'u1', 'date': '2025-01-03', 'content': 'c', 'word_count': 150},
    ]

    r = ev.evaluate(articles, fuzzy_check=True)
    # exact duplicate url detected
    assert r['duplicate_urls_count'] >= 1
    # fuzzy duplicate titles should be non-empty (titles 0 and 1 are similar)
    assert len(r['fuzzy_duplicate_title_pairs']) >= 1


def test_coverage_and_dates_recentness():
    ev = ScrapeEvaluator()
    now = datetime.now(timezone.utc)
    recent = (now - timedelta(days=10)).strftime('%Y-%m-%d')
    old = (now - timedelta(days=100)).strftime('%Y-%m-%d')

    articles = [
        {'title': 'A', 'url': 'u1', 'date': recent, 'content': 'x', 'word_count': 100, 'search_query': 'q1'},
        {'title': 'B', 'url': 'u2', 'date': old, 'content': 'y', 'word_count': 200, 'search_query': 'q1'},
    ]

    r = ev.evaluate(articles)
    assert r['coverage_by_query'].get('q1') == 2
    assert r['date_summary']['count_with_dates'] == 2
    assert r['recent_pct_last_30_days'] == 50.0


def test_link_check_monkeypatched(monkeypatch):
    ev = ScrapeEvaluator()
    articles = [
        {'title': 'A', 'url': 'http://ok', 'date': '2025-01-01', 'content': 'x', 'word_count': 100},
        {'title': 'B', 'url': 'http://notfound', 'date': '2025-01-01', 'content': 'y', 'word_count': 100},
    ]

    class FakeResp:
        def __init__(self, status):
            self.status_code = status

    def fake_head(url, timeout=5, allow_redirects=True):
        if 'ok' in url:
            return FakeResp(200)
        return FakeResp(404)

    monkeypatch.setattr('requests.head', fake_head)

    r = ev.evaluate(articles, link_check=True)
    assert r['link_check'] is not None
    assert r['link_check']['ok'] >= 1
    assert r['link_check']['client_error'] >= 1
