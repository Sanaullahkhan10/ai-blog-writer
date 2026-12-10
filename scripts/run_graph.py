# run_graph.py - graph chalata hai aur blog outputs folder mein save karta hai
import sys
from pathlib import Path

from blog_agent.graph import build_graph

topic = "What is LangGraph and why use it?"
if len(sys.argv) > 1:
    topic = sys.argv[1]

try:
    graph = build_graph()
    # max_concurrency 3: ek waqt mein 3 workers (free tier ki limit ka khayal)
    result = graph.invoke({"topic": topic, "sections": []}, config={"max_concurrency": 3})
except Exception as err:
    print("FAIL:", type(err).__name__, str(err)[:200].replace("\n", " "))
    raise SystemExit(1)

text = result["final_md"]
Path("outputs").mkdir(exist_ok=True)
Path("outputs/latest_blog.md").write_text(text, encoding="utf-8")

print("Sections:", len(result["sections"]))
print("Words:", len(text.split()))
for line in text.splitlines():
    if line.startswith("#"):
        print(line)
