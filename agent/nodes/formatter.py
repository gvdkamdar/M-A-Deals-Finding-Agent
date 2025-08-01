from typing import Dict, Any

def to_markdown(state: Dict[str, Any]) -> Dict[str, Any]:
    doc = state["tagged"]
    m = doc.get("summary_md","") + "\n"
    m += f"**Metrics**: field_accuracy={doc['metrics'].get('field_accuracy')}, "
    m += f"constraint_violations={doc['metrics'].get('constraint_violations')}\n"
    state["markdown"] = m
    return state