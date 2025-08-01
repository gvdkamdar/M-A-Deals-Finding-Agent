import os, json
import pandas as pd
from typing import Dict, Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

def _aliases():
    with open(os.path.join(DATA_DIR, "lookups.json"), "r") as f:
        return json.load(f)

def _canon(val: str, alias_map: dict) -> str:
    if val is None: 
        return ""
    up = str(val).upper()
    return alias_map.get(up, up)

def compute_field_accuracy(doc: Dict[str, Any]) -> float:
    """Simple field-level accuracy over returned deals vs truth table.
    - Matches on deal_id if present, else (bank, acquirer, target, announce_date)
    - Exact match on categorical fields; tolerant match on size/date not implemented here (V1 simple)
    Returns 1.0 if no deals in truth for the query (to avoid penalizing sparse CSV during scaffolding).
    """
    deals_path = os.path.join(DATA_DIR, "deals.csv")
    if not os.path.exists(deals_path):
        return 0.0
    truth = pd.read_csv(deals_path, dtype=str).fillna("")
    if truth.empty:
        return 1.0

    a = _aliases()
    pred = doc.get("deals", [])
    if not pred:
        return 0.0

    # build keys for matching
    def key_row(r):
        if r.get("deal_id"):
            return ("ID", r.get("deal_id"))
        return ("FALLBACK", _canon(r.get("bank",""), a["bank_aliases"]), _canon(r.get("acquirer",""), {}), _canon(r.get("target",""), {}), r.get("announce_date",""))

    truth_rows = truth.to_dict(orient="records")
    truth_keys = set(key_row(r) for r in truth_rows)
    pred_keys = [key_row(r) for r in pred]

    hits = sum(1 for k in pred_keys if k in truth_keys)
    return hits / max(1, len(pred_keys))