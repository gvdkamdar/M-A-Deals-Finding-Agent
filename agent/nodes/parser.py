import os
import re
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

# Optional: try to import judgeval tracer + observe decorator
def _get_tracer():
    try:
        from judgeval.tracer import Tracer, wrap
    except ImportError:
        from judgeval.common.tracer import Tracer, wrap  # type: ignore
    return Tracer(project_name=os.getenv("JUDGMENT_PROJECT", "ib-agent-v1")), wrap

judgment, wrap = _get_tracer()

@judgment.observe(span_type="parser")
def parse_input(state: Dict[str, Any]) -> Dict[str, Any]:
    prompt = state.get("prompt", "")
    # naive parse first; LLM extraction can be added later
    bank = None
    sector = None
    time_range = None

    # Find years
    years = re.findall(r"(20\d{2})", prompt)
    if years:
        start = min(years)
        end = max(years)
        time_range = f"{start}-01-01..{end}-12-31"

    # Heuristics for bank and sector from words
    up = prompt.upper()
    for token in ["JPMC","JPM","J.P. MORGAN","GOLDMAN","GS","MORGAN STANLEY","MS","EVERCORE","EVR"]:
        if token in up:
            bank = token
            break

    for token in ["TECH","TECHNOLOGY","HEALTHCARE","HEALTH CARE","CONSUMER","INDUSTRIALS","MEDIA"]:
        if token in up:
            sector = token
            break

    state["query"] = {"bank": bank or "JPMC", "sector": sector or "TECH", "time_range": time_range or "2023-01-01..2025-12-31"}
    return state