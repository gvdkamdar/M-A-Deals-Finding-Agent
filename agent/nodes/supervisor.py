import os
from typing import Dict, Any
from dotenv import load_dotenv

from scorers.deal_field_accuracy import compute_field_accuracy
from scorers.constraint_satisfaction import check_constraints

load_dotenv()

def _get_tracer():
    try:
        from judgeval.tracer import Tracer, wrap
    except ImportError:
        from judgeval.common.tracer import Tracer, wrap  # type: ignore
    return Tracer(project_name=os.getenv("JUDGMENT_PROJECT", "ib-agent-v1")), wrap

def _get_relevancy_scorer():
    try:
        from judgeval.scorers import AnswerRelevancyScorer
        return AnswerRelevancyScorer(threshold=0.5)
    except Exception:
        return None

def _get_example():
    try:
        from judgeval.data import Example
        return Example
    except Exception:
        return None

judgment, wrap = _get_tracer()
AnswerRelevancyScorer = _get_relevancy_scorer()
Example = _get_example()

@judgment.observe(span_type="supervisor")
def supervise_and_score(state: Dict[str, Any]) -> Dict[str, Any]:
    doc = state["tagged"]
    query = doc["query"]
    # 1) Local, deterministic checks
    field_acc = compute_field_accuracy(doc)  # reads data/deals.csv internally
    constraints_ok = check_constraints(doc)

    metrics = {
        "field_accuracy": field_acc,
        "constraint_violations": 0 if constraints_ok else 1
    }

    # 2) Online eval with judgeval (Answer Relevancy on summary_md)
    if AnswerRelevancyScorer and Example:
        try:
            judgment.async_evaluate(
                scorers=[AnswerRelevancyScorer],
                example=Example(input=str(query), actual_output=doc.get("summary_md","")),
                model=os.getenv("OPENAI_MODEL", "gpt-4.1")
            )
            metrics["relevancy_eval_submitted"] = True
        except Exception as e:
            metrics["relevancy_eval_submitted"] = False
            metrics["relevancy_eval_error"] = str(e)

    doc["metrics"] = metrics
    state["metrics"] = metrics
    return state