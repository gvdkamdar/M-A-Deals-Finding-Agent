from typing import Dict, Any
from datetime import datetime

def _in_range(date_str: str, start: str, end: str) -> bool:
    if not date_str:
        return False
    d = datetime.fromisoformat(date_str)
    return datetime.fromisoformat(start) <= d <= datetime.fromisoformat(end)

def check_constraints(doc: Dict[str, Any]) -> bool:
    q = doc.get("query", {})
    bank = (q.get("bank") or "").upper()
    sector = (q.get("sector") or "").upper()
    start, end = (q.get("time_range") or "1900-01-01..2100-01-01").split("..")
    ok = True
    for d in doc.get("deals", []):
        ok = ok and (d.get("bank","").upper() == bank) and (d.get("sector","").upper() == sector)
        dates = d.get("announce_date") or d.get("close_date")
        ok = ok and _in_range(dates or "", start, end)
    return ok