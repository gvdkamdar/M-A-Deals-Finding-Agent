from typing import TypedDict, Dict, Any
from langgraph.graph import StateGraph, END
from agent.nodes.parser import parse_input
from agent.nodes.planner import plan_tasks
from agent.nodes.researcher import research
from agent.nodes.synthesizer import synthesize
from agent.nodes.tagger import tag_significance
from agent.nodes.supervisor import supervise_and_score
from agent.nodes.formatter import to_markdown

class State(TypedDict, total=False):
    prompt: str
    query: Dict[str, Any]
    tasks: list
    raw_data: Dict[str, Any]
    draft: Dict[str, Any]
    tagged: Dict[str, Any]
    metrics: Dict[str, Any]
    markdown: str
    reloop_count: int

def build_graph():
    g = StateGraph(State)
    g.add_node("parse", parse_input)
    g.add_node("plan", plan_tasks)
    g.add_node("research", research)
    g.add_node("synthesize", synthesize)
    g.add_node("tag", tag_significance)
    g.add_node("supervise", supervise_and_score)
    g.add_node("format", to_markdown)

    g.set_entry_point("parse")
    g.add_edge("parse", "plan")
    g.add_edge("plan", "research")
    g.add_edge("research", "synthesize")
    g.add_edge("synthesize", "tag")
    g.add_edge("tag", "supervise")
    g.add_edge("supervise", "format")
    g.add_edge("format", END)
    return g