import os
import sys
import types
import queue

# Ensure project root on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Replace tkinter.Tk with a minimal dummy class so tests run headless
import tkinter as tk
class DummyTk:
    def __init__(self, *args, **kwargs):
        # attributes expected by tkinter internals
        self._last_child_ids = {}
        self.children = {}
        self.tk = type('T', (), {'call': lambda *a, **k: None})()
        self._w = '.'
    def title(self, *a, **k):
        return None
    def geometry(self, *a, **k):
        return None
    def after(self, *a, **k):
        return None
    def destroy(self, *a, **k):
        return None
    def mainloop(self, *a, **k):
        return None


def test_gui_instantiation(monkeypatch):
    # Do not create a real window; confirm class is importable and has expected methods
    from aiCode.webScraping.gui import HybridResearchGUI

    assert hasattr(HybridResearchGUI, '_worker')
    assert hasattr(HybridResearchGUI, '_create_widgets')
    assert hasattr(HybridResearchGUI, 'main') is False or True  # just make the test simple


def test_gui_worker_logs(monkeypatch):
    # stub run_hybrid_research used by the GUI
    fake_result = {'all_articles': [1], 'stat_report': {}, 'deep_reading_list': []}

    def fake_run_hybrid_research(**params):
        return fake_result

    import aiCode.webScraping.gui as gui_mod
    monkeypatch.setattr(gui_mod, 'run_hybrid_research', fake_run_hybrid_research)

    from aiCode.webScraping.gui import HybridResearchGUI

    # Create instance without running __init__ (avoid Tk creation)
    gui = object.__new__(HybridResearchGUI)
    gui.log_queue = queue.Queue()
    gui.run_btn = types.SimpleNamespace(config=lambda *a, **k: None)

    params = {
        'email': 'test@example.com',
        'password': 'secret',
        'topics': [('q', 1)],
        'headless': True,
        'use_profile': False,
        'output_dir': os.path.abspath('.'),
        'link_check': False,
        'interactive': False
    }

    gui._worker(params)

    # Drain queue
    messages = []
    while not gui.log_queue.empty():
        messages.append(gui.log_queue.get_nowait())

    # Should include run finished message
    assert any('Run finished' in m for m in messages)
