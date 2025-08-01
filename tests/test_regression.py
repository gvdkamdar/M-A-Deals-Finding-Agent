import json, os
import pytest
from agent.graph import build_graph
from langgraph.graph import END

THRESHOLDS = {
    "field_accuracy": 0.85,
    "relevancy": 0.80,   # will be reported asynchronously; not enforced in test
    "constraint_violations": 0
}

@pytest.mark.parametrize("qline", open(os.path.join("evals","queries.jsonl")).read().splitlines())
def test_regression(qline):
    item = json.loads(qline)
    prompt = item["query"]
    g = build_graph()
    state = {"prompt": prompt}
    final = g.compile().invoke(state)  # sync run
    metrics = final.get("metrics", {})
    assert metrics.get("field_accuracy", 0.0) >= THRESHOLDS["field_accuracy"]
    assert metrics.get("constraint_violations", 1) == THRESHOLDS["constraint_violations"]