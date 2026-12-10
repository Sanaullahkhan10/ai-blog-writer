# check_router.py - router 3 alag topics par kya faisla karta hai
from blog_agent.nodes.router import router_node

topics = [
    "What is a Python list and how does it work?",
    "Latest LangGraph features released this month",
    "What is LangGraph and why use it?",
]
for topic in topics:
    print("Topic:", topic)
    try:
        result = router_node({"topic": topic})
        print("   mode:", result["mode"], "| recency_days:", result["recency_days"])
        print("   reason:", result["route_reason"][:100])
        print("   queries:", result["queries"])
    except Exception as err:
        print("   FAIL ->", type(err).__name__, str(err)[:120].replace("\n", " "))
