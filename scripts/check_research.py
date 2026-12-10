# check_research.py - research node ko 2 asli cases par chalata hai
from blog_agent.nodes.research import research_node

cases = [
    {
        "mode": "hybrid",
        "recency_days": 90,
        "queries": ["what is LangGraph use cases", "LangGraph features Python tutorial"],
    },
    {
        "mode": "open_book",
        "recency_days": 30,
        "queries": ["LangGraph latest features this month"],
    },
]
for case in cases:
    print("Mode:", case["mode"], "| recency_days:", case["recency_days"])
    result = research_node(case)
    print("   evidence count:", len(result["evidence"]))
    for item in result["evidence"]:
        print("   -", item.published_at, "|", item.source, "|", item.title[:55])
