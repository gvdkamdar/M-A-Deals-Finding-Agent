from typing import Dict, Any

def plan_tasks(state: Dict[str, Any]) -> Dict[str, Any]:
    q = state["query"]
    # V1: always query CSV; web search optional in demo, not in CI
    state["tasks"] = [
        {"type": "csv_filter", "params": q},
        {"type": "web_search", "params": q, "optional": True},
    ]
    return state