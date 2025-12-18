import os
import sys
import tempfile
import types
# ensure project root is on sys.path for test imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# provide a tiny fake textblob for tests (so tests don't require the package)
fake_textblob = types.ModuleType('textblob')
class FakeTextBlob:
    def __init__(self, text):
        self.sentiment = types.SimpleNamespace(polarity=0.0)
fake_textblob.TextBlob = FakeTextBlob
sys.modules['textblob'] = fake_textblob

from aiCode.webScraping.newFScrape import run_hybrid_research


class FakeScraper:
    def __init__(self, headless=False, use_profile=True):
        self.logged_in = False

    def login(self, email, password):
        self.logged_in = True
        return True

    def collect_dataset(self, query, target_articles=10, rate_limit=5):
        # return small synthetic dataset
        return [
            {
                'title': f'{query} article 1',
                'url': f'https://example.com/{query.replace(" ", "_")}/1',
                'content': 'This is a test article about ' + query,
                'date': '2025-01-01',
                'word_count': 200,
            }
        ]

    def close(self):
        pass


class FakeStorage:
    def __init__(self, base_dir='out'):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)

    def save_all(self, dataset, query):
        # do nothing but simulate
        return True


def test_run_hybrid_with_fake_scraper(tmp_path):
    outdir = tmp_path / 'out'
    topics = [("test query", 1)]

    res = run_hybrid_research(
        email='test@example.com',
        password='secret',
        topics=topics,
        headless=True,
        use_profile=False,
        output_dir=str(outdir),
        interactive=False,
        scraper_cls=FakeScraper,
        storage_cls=FakeStorage
    )

    assert isinstance(res, dict)
    assert 'all_articles' in res
    assert len(res['all_articles']) == 1
    assert res['stat_report'] is not None
    assert os.path.exists(os.path.join(str(outdir), 'deep_reading_list.json'))
