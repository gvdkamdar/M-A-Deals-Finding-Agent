from typing import Dict, Any, List

def _to_json(query: Dict[str, Any], rows: List[dict]) -> Dict[str, Any]:
    return {
        "query": query,
        "deals": [
            {
                "deal_id": r.get("deal_id"),
                "bank": r.get("bank"),
                "sector": r.get("sector"),
                "role": r.get("role"),
                "acquirer": r.get("acquirer"),
                "target": r.get("target"),
                "size_usd": float(r["size_usd"]) if r.get("size_usd") not in (None, "", "nan") else None,
                "announce_date": r.get("announce_date"),
                "close_date": r.get("close_date"),
                "source_ids": (r.get("source_ids") or "").split("|") if r.get("source_ids") else [],
                "source_urls": r.get("source_urls", []),
                "tags": []
            } for r in rows[:5]  # cap at 5 for V1
        ],
        "summary_md": "",
        "metrics": {}
    }

def _markdown_from_json(doc: Dict[str, Any]) -> str:
    lines = []
    q = doc["query"]
    lines.append(f"### Deals for **{q['bank']}** in **{q['sector']}** ({q['time_range']})\n")
    for d in doc["deals"]:
        if not d: 
            continue
        size = f"${int(d['size_usd']):,}" if d.get("size_usd") else "N/A"
        link = d["source_urls"][0] if d.get("source_urls") else ""
        lines.append(f"- **{d.get('acquirer','?')} → {d.get('target','?')}** — {size} — {d.get('role','?')}  " + (f"[source]({link})" if link else ""))
    return "\n".join(lines) + "\n"

def synthesize(state: Dict[str, Any]) -> Dict[str, Any]:
    rows = state["raw_data"].get("rows", [])
    doc = _to_json(state["query"], rows)
    doc["summary_md"] = _markdown_from_json(doc)
    state["draft"] = doc
    return state