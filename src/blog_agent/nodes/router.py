# router.py - faisla karta hai: research chahiye ya nahi
from blog_agent.llm import get_llm
from blog_agent.schemas import RouterDecision
from blog_agent.state import State


def router_node(state: State) -> dict:
    topic = state["topic"]
    router = get_llm(temperature=0).with_structured_output(RouterDecision)

    prompt = (
        "Decide how to research a blog topic.\n"
        "Topic: " + topic + "\n"
        "Modes:\n"
        "- closed_book: evergreen concepts, no web search needed.\n"
        "- hybrid: evergreen base, but some facts (versions, tools) may be recent.\n"
        "- open_book: news, latest releases, prices, anything time-sensitive.\n"
        "For hybrid and open_book give 2 to 3 short search queries (max 8 words each).\n"
        "recency_days: 7 for news, 30 or 90 for fast-moving tools, null for evergreen.\n"
    )
    decision = router.invoke(prompt)

    queries = decision.queries[:3]
    recency = decision.recency_days

    # Safety: closed_book mein queries aur recency ki zaroorat nahi
    if decision.mode == "closed_book":
        queries = []
        recency = None
    # Safety: research mode mein queries khali hon to topic hi query bana do
    elif len(queries) == 0:
        queries = [topic]

    return {
        "mode": decision.mode,
        "route_reason": decision.reason,
        "queries": queries,
        "recency_days": recency,
    }
