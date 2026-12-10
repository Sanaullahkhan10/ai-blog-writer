# graph.py - router -> (research) -> orchestrator -> workers (parallel) -> reducer
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from blog_agent.nodes.image_finalize import image_finalize_node
from blog_agent.nodes.image_generate import image_generate_node
from blog_agent.nodes.image_planner import image_planner_node
from blog_agent.nodes.orchestrator import orchestrator_node
from blog_agent.nodes.reducer import reducer_node
from blog_agent.nodes.research import research_node
from blog_agent.nodes.router import router_node
from blog_agent.nodes.worker import worker_node
from blog_agent.state import State


def route_after_router(state: State) -> str:
    # closed_book: seedha orchestrator; baaki modes: pehle research
    if state.get("mode") == "closed_book":
        return "orchestrator"
    return "research"


def fan_out_to_workers(state: State) -> list:
    # Har task ke liye ek alag worker bhejo
    sends = []
    for task in state["plan"].tasks:
        sends.append(Send("worker", {"task": task, "plan": state["plan"], "evidence": state.get("evidence", [])}))
    return sends


def build_graph():
    builder = StateGraph(State)
    builder.add_node("router", router_node)
    builder.add_node("research", research_node)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("worker", worker_node)
    builder.add_node("reducer", reducer_node)
    builder.add_node("image_planner", image_planner_node)
    builder.add_node("image_finalize", image_finalize_node)
    builder.add_node("image_generate", image_generate_node)

    builder.add_edge(START, "router")
    builder.add_conditional_edges(
        "router",
        route_after_router,
        {"orchestrator": "orchestrator", "research": "research"},
    )
    builder.add_edge("research", "orchestrator")
    builder.add_conditional_edges("orchestrator", fan_out_to_workers, ["worker"])
    builder.add_edge("worker", "reducer")
    builder.add_edge("reducer", "image_planner")
    builder.add_edge("image_planner", "image_generate")
    builder.add_edge("image_generate", "image_finalize")
    builder.add_edge("image_finalize", END)
    return builder.compile()
