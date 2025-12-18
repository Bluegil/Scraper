import os
import sys
# Ensure project root on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import aiCode.webScraping.newFScrape as nf


def test_cli_parsing_and_invocation(monkeypatch):
    captured = {}

    def fake_runner(**kwargs):
        # return kwargs so main returns something inspectable
        return kwargs

    monkeypatch.setattr(nf, 'run_hybrid_research', fake_runner)

    argv = [
        '--email', 'tester@example.com',
        '--password', 's3cret',
        '--topic', 'BRICS emerging markets:30',
        '--topic', 'banking crisis',
        '--headless',
        '--link-check',
        '--output-dir', 'outdir',
        '--rate-limit', '2',
        '--non-interactive',
    ]

    result = nf.main(argv)

    assert isinstance(result, dict)
    assert result['email'] == 'tester@example.com'
    assert result['password'] == 's3cret'
    assert result['headless'] is True
    assert result['link_check'] is True
    assert result['output_dir'] == 'outdir'
    assert result['rate_limit'] == 2
    # topics should be parsed into list of tuples
    assert ('BRICS emerging markets', 30) in result['topics']
    assert ('banking crisis', 40) in result['topics']
