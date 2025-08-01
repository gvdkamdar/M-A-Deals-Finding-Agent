import pandas as pd
from typing import Dict, Any

def tag_significance(state: Dict[str, Any]) -> Dict[str, Any]:
    doc = state["draft"]
    deals = doc.get("deals", [])
    # simple percentile-based MEGA_DEAL per sector within the current result set (V1 approximation)
    sizes = [d["size_usd"] for d in deals if d.get("size_usd")]
    if sizes:
        s = pd.Series(sizes).dropna()
        p90 = s.quantile(0.9)
        for d in deals:
            if d.get("size_usd") and d["size_usd"] >= p90:
                d["tags"].append("MEGA_DEAL")
    state["tagged"] = doc
    return state