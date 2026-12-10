# graph.py - LangGraph ka naksha: orchestrator -> workers (parallel) -> reducer
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from blog_agent.nodes.orchestrator import orchestrator_node
from blog_agent.nodes.reducer import reducer_node
from blog_agent.nodes.worker import worker_node
from blog_agent.state import State


def fan_out_to_workers(state: State) -> list:
    # Har task ke liye ek alag worker bhejo (Send = "is task ko is worker ko do")
    sends = []
    for task in state["plan"].tasks:
        sends.append(Send("worker", {"task": task, "plan": state["plan"]}))
    return sends


def build_graph():
    builder = StateGraph(State)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("worker", worker_node)
    builder.add_node("reducer", reducer_node)

    builder.add_edge(START, "orchestrator")
    builder.add_conditional_edges("orchestrator", fan_out_to_workers, ["worker"])
    builder.add_edge("worker", "reducer")
    builder.add_edge("reducer", END)
    return builder.compile()
