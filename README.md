# Hybrid Research Tool

[![CI](https://github.com/Bluegil/Scraper/actions/workflows/ci.yml/badge.svg)](https://github.com/Bluegil/Scraper/actions/workflows/ci.yml)
[![Codecov](https://codecov.io/gh/Bluegil/Scraper/branch/main/graph/badge.svg)](https://codecov.io/gh/Bluegil/Scraper)

A lightweight research pipeline that scrapes FT articles, performs statistical analysis, and surfaces articles for deep reading.

## Features
- Broad sampling by topic using Selenium-based scraper
- Statistical analysis (descriptive, temporal, keyword, comparative, correlations)
- Scrape evaluation (completeness, duplicates, freshness)
- Simple Tkinter GUI for interactive runs

## Installation
Create a Python 3.10+ virtual environment and install runtime dependencies:

```bash
# from project root
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# (Optional) install dev deps
pip install -r requirements-dev.txt
```

## Quick Usage
Non-interactive (recommended for automation / GUI):

```python
from aiCode.webScraping.newFScrape import run_hybrid_research
run_hybrid_research(email='you@example.com', password='secret', interactive=False)
```

Interactive GUI:

```bash
python -m aiCode.webScraping.gui
# or
python aiCode/webScraping/gui.py
```

## CLI Usage (new)

You can run the complete workflow from the command line using the module entrypoint. This is useful for quick runs or automation.

Note on CI / Code Coverage: This project uploads coverage to Codecov from the GitHub Actions workflow. If your repository is private, set a `CODECOV_TOKEN` secret in the repository settings so uploads succeed; otherwise the upload step will still run but may be a no-op.

Note on the scraper backend:
- The workflow uses `FTResearchScraper` and `DataStorage` by default. If the optional external package `ft_trend_analyzer` is installed, it will be used automatically.
- If `ft_trend_analyzer` is not available, the code falls back to the built-in implementations in `aiCode.webScraping.finalScrape` so the pipeline remains runnable without extra installs.

Example:

```bash
# Basic non-interactive run (prompts for credentials if missing):
python -m aiCode.webScraping.newFScrape --email you@example.com --password secret --topic "BRICS emerging markets:30" --headless --output-dir outdir

# Pass multiple topics (format: "query[:target]") and enable link checking:
python -m aiCode.webScraping.newFScrape \
	--email you@example.com --password secret \
	--topic "banking crisis:40" --topic "black swan events" \
	--link-check --non-interactive
```

Supported flags:

- `--email` and `--password`: credentials for the scraper; omit to be prompted (unless `--non-interactive` is set).
- `--topic`: repeatable; provide `"query"` or `"query:target"` (default target is 40 articles).
- `--headless`: run the browser headless.
- `--no-profile`: do not reuse an existing browser profile.
- `--output-dir`: directory to write evaluation and analysis artifacts (default: `hybrid_research_output`).
- `--link-check`: enable optional HTTP link validation during evaluation (slower).
- `--rate-limit`: integer; passed to scraper to control scraping rate (default: 5).
- `--non-interactive`: do not prompt for missing credentials.
- `-v/--verbose`: print a JSON summary of run artifacts on completion.

For a short runnable example and a topics-file wrapper, see `docs/cli_example.md`.

A ready-to-run example script is available at `examples/run_example.py` (it prints the CLI command and only executes it if `RUN_EXAMPLE=1` is set in the environment).

## Testing
Run the focused tests locally:

```bash
./bin/pytest -q tests/test_run_hybrid_research.py
./bin/pytest -q tests/test_gui.py
```

## Notes
- `textblob` is used for sentiment by default. Tests stub a minimal TextBlob to avoid heavy dependencies.
- For improved fuzzy duplicate detection, consider adding `rapidfuzz` (listed in `requirements.txt`).
- Selenium requires a browser driver (chromedriver/geckodriver). Configure the driver matching your browser and OS.

## Contribution
- Add tests under `tests/` and follow the existing patterns (injected `scraper_cls` / `storage_cls` to avoid network access).
- Update `requirements.txt` when introducing runtime dependencies.
