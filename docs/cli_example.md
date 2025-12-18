# CLI Example — Hybrid Research Tool

This short example shows how to run the full workflow from the command line and what to expect in the output directory.

## Basic run (non-interactive)

```bash
# Run two topics, headless browser, write outputs to 'outdir'
python -m aiCode.webScraping.newFScrape \
  --email you@example.com --password secret \
  --topic "BRICS emerging markets:30" --topic "banking crisis:40" \
  --headless --non-interactive --output-dir outdir
```

What this produces in `outdir/`:

- `evaluation.json` — JSON report with completeness, duplicates, fuzzy matches, coverage by query, and (optional) link checks.
- `statistical_report.json` — results from `StatisticalAnalyzer.generate_comprehensive_report()`.
- `analysis_charts.png` — a 2x2 layout of key charts (sentiment over time, distribution, topic counts, sentiment by topic).
- `deep_reading_list.json` — curated list of key articles for deeper reading.

## Using a topics file (example)

If you prefer to maintain topics in a small JSON file, you can convert the file to `--topic` flags in a small wrapper script:

`topics.json`:
```json
[
  ["BRICS emerging markets", 30],
  ["banking crisis", 40]
]
```

Quick wrapper to call the CLI (example):
```bash
python - <<'PY'
import json, subprocess
topics = json.load(open('topics.json'))
cmd = ['python', '-m', 'aiCode.webScraping.newFScrape', '--email', 'you@example.com', '--password', 'secret', '--non-interactive']
for q, n in topics:
    cmd += ['--topic', f"{q}:{n}"]
subprocess.run(cmd)
PY
```

---

Tips:
- For larger runs, increase `--rate-limit` to avoid being blocked by the site.
- Use `--link-check` only when you need link validation; it performs network HEAD checks and can slow the run.
- See `README.md` for the full flag list and examples.
