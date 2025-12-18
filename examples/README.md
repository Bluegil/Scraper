# Examples

This folder contains simple examples that show how to run the Hybrid Research pipeline.

## `topics.json`
A simple JSON array of `["query", target]` pairs. These are used by `run_example.py` to construct CLI commands.

## `run_example.py`
A small helper that builds a CLI command for `python -m aiCode.webScraping.newFScrape` and prints it.

- Dry-run (default): prints the constructed command and exits.
- To actually run the pipeline, set `RUN_EXAMPLE=1` in your environment and run the script.
- For safe demos and tests, you can set `USE_FAKE_SCRAPER=1` and the script will call the programmatic `run_hybrid_research` directly (tests monkeypatch this to avoid network/GUI/browser activity).

Example:

```bash
python examples/run_example.py
# to execute (ensure credentials and webdriver configured):
RUN_EXAMPLE=1 python examples/run_example.py
# to run a safe in-process demo (for tests / docs):
RUN_EXAMPLE=1 USE_FAKE_SCRAPER=1 python examples/run_example.py
```
