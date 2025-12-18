"""Example runner for the Hybrid Research CLI.

This script prints a fully-built CLI command that calls the module entrypoint.
To actually run the scraping pipeline, set the environment variable RUN_EXAMPLE=1.

This avoids accidental long-running network/browser activity when users inspect the example.
"""

import json
import os
import shlex
import subprocess

ROOT_PY = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TOPICS_FILE = os.path.join(os.path.dirname(__file__), 'topics.json')


def build_command():
    with open(TOPICS_FILE) as f:
        topics = json.load(f)

    cmd = ['python', '-m', 'aiCode.webScraping.newFScrape', '--non-interactive']
    cmd += ['--email', os.environ.get('HYBRID_EMAIL', 'you@example.com')]
    cmd += ['--password', os.environ.get('HYBRID_PASSWORD', 'secret')]
    cmd += ['--output-dir', os.environ.get('HYBRID_OUTPUT', 'outdir')]
    cmd += ['--headless']

    for q, n in topics:
        cmd += ['--topic', f"{q}:{n}"]

    return cmd, topics


def main(run_example=os.environ.get('RUN_EXAMPLE') == '1'):
    """Construct and optionally run the example CLI command.

    If the environment variable `USE_FAKE_SCRAPER` is set, this function will
    call `run_hybrid_research` directly (so tests can monkeypatch that
    function) instead of launching a subprocess.
    """

    cmd, topics = build_command()

    print('Constructed CLI command:')
    print(' '.join(shlex.quote(p) for p in cmd))

    if not run_example:
        print('\nDry run. To execute the pipeline, set RUN_EXAMPLE=1 in your environment and run this script again.')
        return cmd

    # Decide whether to run using a fake in-process runner (tests / examples) or as a subprocess
    use_fake = os.environ.get('USE_FAKE_SCRAPER') == '1'

    if use_fake:
        print('\nRunning the example using an in-process fake runner (for demos/tests)')
        # Define a small FakeScraper and FakeStorage that mimic real interfaces used by the workflow.
        class FakeScraper:
            def __init__(self, headless=False, use_profile=True):
                self.headless = headless
                self.use_profile = use_profile
            def login(self, email, password):
                return True
            def collect_dataset(self, query, target_articles=10, rate_limit=5):
                return [
                    {
                        'title': f'{query} article 1',
                        'url': f'https://example.com/{query.replace(" ", "_")}/1',
                        'content': f'This is a fake article about {query}',
                        'date': '2025-01-01',
                        'word_count': 200,
                        'search_query': query
                    }
                ]
            def close(self):
                return None

        class FakeStorage:
            def __init__(self, base_dir='out'):
                self.base_dir = base_dir
                os.makedirs(base_dir, exist_ok=True)
            def save_all(self, dataset, query):
                # Save a small JSON sample for inspection
                p = os.path.join(self.base_dir, f'sample_{query.replace(" ", "_")}.json')
                with open(p, 'w') as f:
                    json.dump(dataset, f, indent=2)
                return True

        # Import the real runner and call it with the test doubles.
        from aiCode.webScraping.newFScrape import run_hybrid_research

        result = run_hybrid_research(
            email=os.environ.get('HYBRID_EMAIL', 'you@example.com'),
            password=os.environ.get('HYBRID_PASSWORD', 'secret'),
            topics=topics,
            headless=True,
            use_profile=False,
            output_dir=os.environ.get('HYBRID_OUTPUT', 'outdir'),
            link_check=False,
            interactive=False,
            scraper_cls=FakeScraper,
            storage_cls=FakeStorage
        )

        print('\nFinished in-process run (fake runner)')
        return result

    print('\nRunning the example (this will start the scraper, so ensure credentials and driver are configured)')
    subprocess.run(cmd)
    return cmd


if __name__ == '__main__':
    main()
