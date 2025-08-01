# IB Deal Research Agent (V1) — Traced & Evaluated with judgeval

This is a V1, offline-first agent that:
- Parses a query like “Get deals for JPMC in tech from 2023–2025”
- Retrieves normalized deals from a static CSV (`data/deals.csv`) and frozen sources (`data/sources.csv`)
- Synthesizes a JSON + Markdown report
- Runs evaluations: field accuracy & constraint checks (local), Answer Relevancy (judgeval online evals)
- Exposes traces (per-node spans) with cost/latency

## Quickstart

```bash
# 1) Create & activate virtual env (example with venv)
python3 -m venv .venv
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Set env (copy .env.example to .env and add keys)
cp .env.example .env

# 4) Run a sample query (demo mode)
python run.py "Get deals for JPMC in tech from 2023-2025"

# 5) Run tests (frozen mode; CI uses the same)
pytest -q
```

## Data

Put normalized rows in `data/deals.csv` and `data/sources.csv`. See column headers in those files.

## Structure

```
ib-agent/
  agent/
    graph.py
    nodes/
      parser.py
      planner.py
      researcher.py
      synthesizer.py
      tagger.py
      supervisor.py
      formatter.py
  data/
    deals.csv
    sources.csv
    lookups.json
  evals/
    queries.jsonl
  scorers/
    deal_field_accuracy.py
    constraint_satisfaction.py
  tests/
    test_regression.py
  run.py
  requirements.txt
  .env.example
  .github/workflows/ci.yml
```

## Notes
- Demo mode may perform web search (optional), but all **tests** run in **frozen mode** (CSV only) for determinism.
- V2 roadmap: EDGAR ingestion, competitor/impact reasoning, judgeval custom scorers for field accuracy & constraints.