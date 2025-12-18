import sys
import os
sys.path.insert(0, os.path.abspath('aiCode/webScraping'))

from scrape_evaluator import ScrapeEvaluator


def sample_articles():
    return [
        {'title':'A','url':'u1','date':'2023-01-01','content':'x','word_count':100,'search_query':'q1'},
        {'title':'B','url':'u2','date':'2023-01-02','content':'y','word_count':200,'search_query':'q1'},
        {'title':'A','url':'u1','date':'2023-01-03','content':'z','word_count':150,'search_query':'q2'},
    ]


def test_completeness_and_duplicates():
    ev = ScrapeEvaluator()
    r = ev.evaluate(sample_articles())
    assert r['total_articles'] == 3
    assert r['duplicate_urls_count'] >= 1
    assert 'completeness_pct' in r
