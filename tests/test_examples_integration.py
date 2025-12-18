import os
import sys
import json
import types

# Ensure project root on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from examples import run_example


def test_build_command_and_dry_run(tmp_path, monkeypatch):
    # Point to a temporary topics file
    tfile = tmp_path / 'topics.json'
    tfile.write_text(json.dumps([['q1', 2]]))

    monkeypatch.setenv('HYBRID_OUTPUT', str(tmp_path / 'outdir'))

    # Ensure the module reads from our temp file
    monkeypatch.setenv('PYTHONPATH', os.getcwd())
    # Monkeypatch file path inside module
    run_example.TOPICS_FILE = str(tfile)

    cmd = run_example.main(run_example=False)
    assert isinstance(cmd, list)
    assert any('--topic' in p or 'q1:2' in p for p in cmd)


def test_in_process_fake_run_invokes_runner(monkeypatch, tmp_path):
    # Setup topics file
    tfile = tmp_path / 'topics.json'
    tfile.write_text(json.dumps([['fake topic', 1]]))
    run_example.TOPICS_FILE = str(tfile)

    # Set flags to run the example in-process
    monkeypatch.setenv('RUN_EXAMPLE', '1')
    monkeypatch.setenv('USE_FAKE_SCRAPER', '1')

    called = {}

    def fake_runner(**kwargs):
        called['kwargs'] = kwargs
        return {'ok': True}

    # Monkeypatch the real runner used by examples to avoid heavy work
    import aiCode.webScraping.newFScrape as nf
    monkeypatch.setattr(nf, 'run_hybrid_research', fake_runner)

    res = run_example.main(run_example=True)

    assert res == {'ok': True}
    assert 'kwargs' in called
    assert called['kwargs']['topics'][0][0] == 'fake topic'
    assert called['kwargs']['interactive'] is False
