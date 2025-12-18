"""Scrape evaluation utilities

Provides a ScrapeEvaluator class that computes simple quality metrics for a
list of article dicts produced by the scraper. Metrics are JSON-serializable
and intentionally conservative (no heavy HTTP checks by default).

Usage example:
    from scrape_evaluator import ScrapeEvaluator
    evaluator = ScrapeEvaluator()
    report = evaluator.evaluate(articles, link_check=False)
    evaluator.save_report(report, 'hybrid_research_output/evaluation.json')
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import difflib
import math
import statistics
import requests


class ScrapeEvaluator:
    """Compute simple evaluation metrics for scraped articles.

    The evaluator expects a list of dicts where each article contains at least
    keys like 'title', 'url', 'date', 'content', 'word_count', 'search_query'.
    """

    REQUIRED_FIELDS = ['title', 'url', 'date', 'content', 'word_count']

    def __init__(self):
        pass

    def _is_missing(self, value):
        return value is None or (isinstance(value, str) and value.strip() == '')

    def evaluate(self, articles, link_check=False, max_link_checks=100, fuzzy_check=False, fuzzy_threshold=0.9, fuzzy_max_comparisons=1000):
        """Return a JSON-serializable evaluation report.

        Parameters
        - articles: list of dicts
        - link_check: if True, perform lightweight HTTP HEAD requests on a
          sample of URLs (slow; default False)
        - max_link_checks: maximum number of links to check when link_check=True
        - fuzzy_check: if True, perform fuzzy duplicate detection on titles
        - fuzzy_threshold: similarity threshold (0.0-1.0) for fuzzy duplicates
        - fuzzy_max_comparisons: approximate cap on comparisons (defaults 1000)
        """
        report = {}
        total = len(articles)
        report['total_articles'] = total

        # Missing fields
        missing = {f: 0 for f in self.REQUIRED_FIELDS}
        for a in articles:
            for f in self.REQUIRED_FIELDS:
                if f not in a or self._is_missing(a.get(f)):
                    missing[f] += 1
        report['missing_fields'] = missing
        complete_count = sum(1 for a in articles if all((f in a and not self._is_missing(a.get(f))) for f in self.REQUIRED_FIELDS))
        report['completeness_pct'] = round(complete_count / total * 100, 2) if total > 0 else None

        # Duplicates (exact)
        urls = [a.get('url') for a in articles if a.get('url')]
        unique_urls = len(set(urls))
        report['duplicate_urls_count'] = total - unique_urls
        report['duplicate_urls_pct'] = round((total - unique_urls) / total * 100, 2) if total > 0 else None

        titles = [a.get('title') for a in articles if a.get('title')]
        unique_titles = len(set(titles))
        report['duplicate_titles_count'] = total - unique_titles
        report['duplicate_titles_pct'] = round((total - unique_titles) / total * 100, 2) if total > 0 else None

        # Optional fuzzy duplicate detection (titles)
        fuzzy_pairs = []
        if fuzzy_check and titles:
            # Prefer rapidfuzz if available for speed/accuracy
            try:
                from rapidfuzz import fuzz
                use_rapidfuzz = True
            except Exception:
                use_rapidfuzz = False

            n = len(titles)
            # compute a conservative limit for O(n^2) checks
            limit = min(n, int(math.sqrt(fuzzy_max_comparisons)) + 1)
            sample_titles = titles[:limit]

            for i in range(len(sample_titles)):
                for j in range(i + 1, len(sample_titles)):
                    a_title = sample_titles[i]
                    b_title = sample_titles[j]
                    if use_rapidfuzz:
                        score = fuzz.ratio(a_title, b_title) / 100.0  # 0-1
                    else:
                        score = difflib.SequenceMatcher(None, a_title, b_title).ratio()

                    if score >= fuzzy_threshold:
                        fuzzy_pairs.append({'a': a_title, 'b': b_title, 'score': round(score, 3)})
        report['fuzzy_duplicate_title_pairs'] = fuzzy_pairs

        # Coverage by topic/query if present
        queries = [a.get('search_query') for a in articles if a.get('search_query')]
        report['coverage_by_query'] = dict(Counter(queries))

        # Dates / freshness
        parsed_dates = []
        missing_dates = 0
        for a in articles:
            d = a.get('date')
            if self._is_missing(d):
                missing_dates += 1
                continue
            if isinstance(d, str):
                try:
                    parsed = datetime.fromisoformat(d)
                except Exception:
                    try:
                        parsed = datetime.strptime(d, '%Y-%m-%d')
                    except Exception:
                        parsed = None
            elif isinstance(d, datetime):
                parsed = d
            else:
                parsed = None
            if parsed:
                # normalize parsed dates to timezone-aware UTC for safe comparisons
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                else:
                    parsed = parsed.astimezone(timezone.utc)
                parsed_dates.append(parsed)
            else:
                missing_dates += 1

        report['date_summary'] = {
            'min': min(parsed_dates).isoformat() if parsed_dates else None,
            'max': max(parsed_dates).isoformat() if parsed_dates else None,
            'missing_dates': missing_dates,
            'count_with_dates': len(parsed_dates)
        }

        if parsed_dates:
            now = datetime.now(timezone.utc)
            recent_cutoff = now - timedelta(days=30)
            recent_pct = sum(1 for d in parsed_dates if d >= recent_cutoff) / len(parsed_dates) * 100
            report['recent_pct_last_30_days'] = round(recent_pct, 2)
        else:
            report['recent_pct_last_30_days'] = None

        # Word count stats
        word_counts = [a.get('word_count') for a in articles if isinstance(a.get('word_count'), (int, float))]
        if word_counts:
            report['word_count'] = {
                'mean': statistics.mean(word_counts),
                'median': statistics.median(word_counts),
                'min': min(word_counts),
                'max': max(word_counts)
            }
        else:
            report['word_count'] = None

        # Optional link checking (sampled)
        report['link_check'] = None
        if link_check and urls:
            import random
            sample = urls[:max_link_checks]
            statuses = {'ok': 0, 'redirect': 0, 'client_error': 0, 'server_error': 0, 'other': 0}
            for u in sample:
                try:
                    resp = requests.head(u, timeout=5, allow_redirects=True)
                    status = resp.status_code
                    if 200 <= status < 300:
                        statuses['ok'] += 1
                    elif 300 <= status < 400:
                        statuses['redirect'] += 1
                    elif 400 <= status < 500:
                        statuses['client_error'] += 1
                    elif 500 <= status < 600:
                        statuses['server_error'] += 1
                    else:
                        statuses['other'] += 1
                except Exception:
                    statuses['other'] += 1
            report['link_check'] = statuses

        # Heuristic summary score (0-1)
        score = 0.0
        if total > 0:
            score += (report['completeness_pct'] or 0) / 100 * 0.6
            score += (100 - (report['duplicate_urls_pct'] or 0)) / 100 * 0.2
            # recent coverage improves score slightly
            recent = report.get('recent_pct_last_30_days') or 0
            score += min(recent / 100, 1.0) * 0.2
        report['summary_score'] = round(score, 3)

        return report

    def save_report(self, report, path):
        with open(path, 'w') as f:
            json.dump(report, f, indent=2, default=str)


if __name__ == "__main__":
    print("ScrapeEvaluator module — import and call ScrapeEvaluator().evaluate(articles)")
