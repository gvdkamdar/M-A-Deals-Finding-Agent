import os
import json
import pandas as pd
from typing import Dict, Any, List
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data")

def _normalize_bank(name: str, aliases: dict) -> str:
    up = (name or "").upper()
    return aliases.get(up, up)

def _in_range(date_str: str, start: str, end: str) -> bool:
    if not date_str:
        return False
    d = datetime.fromisoformat(date_str)
    return datetime.fromisoformat(start) <= d <= datetime.fromisoformat(end)

def research(state: Dict[str, Any]) -> Dict[str, Any]:
    q = state["query"]
    bank, sector = q["bank"], q["sector"]
    start, end = q["time_range"].split("..")

    lookups_path = os.path.join(DATA_DIR, "lookups.json")
    with open(lookups_path, "r") as f:
        lookups = json.load(f)

    deals_path = os.path.join(DATA_DIR, "deals.csv")
    sources_path = os.path.join(DATA_DIR, "sources.csv")
    deals = pd.read_csv(deals_path, dtype=str).fillna("")
    sources = pd.read_csv(sources_path, dtype=str).fillna("")

    deals["bank"] = deals["bank"].str.upper().map(lambda x: lookups["bank_aliases"].get(x, x))
    deals["sector"] = deals["sector"].str.upper().map(lambda x: lookups["sector_aliases"].get(x, x))

    # numeric size_usd
    if "size_usd" in deals.columns:
        deals["size_usd"] = pd.to_numeric(deals["size_usd"], errors="coerce")

    # filter
    filtered = deals[
        (deals["bank"] == _normalize_bank(bank, lookups["bank_aliases"])) &
        (deals["sector"] == lookups["sector_aliases"].get(sector.upper(), sector.upper()))
    ].copy()

    # date filtering by announce_date if present, else close_date
    def date_ok(row):
        d = row.get("announce_date") or row.get("close_date")
        return _in_range(d, start, end)
    if not filtered.empty:
        filtered = filtered[filtered.apply(date_ok, axis=1)]

    # join frozen sources
    src_map = {r.source_id: r.url for r in sources.itertuples(index=False)} if not sources.empty else {}
    out = filtered.to_dict(orient="records")
    for r in out:
        sids = (r.get("source_ids") or "").split("|") if r.get("source_ids") else []
        r["source_urls"] = [src_map.get(sid, "") for sid in sids if sid]

    state["raw_data"] = {"rows": out}
    return state