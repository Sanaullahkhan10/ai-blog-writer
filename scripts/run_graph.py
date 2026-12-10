# run_graph.py - poora graph chalata hai aur blog outputs folder mein save karta hai
import sys
from pathlib import Path

from blog_agent.graph import build_graph

topic = "Latest LangGraph features released this month"
if len(sys.argv) > 1:
    topic = sys.argv[1]

try:
    graph = build_graph()
    result = graph.invoke({"topic": topic, "sections": []}, config={"max_concurrency": 3})
except Exception as err:
    print("FAIL:", type(err).__name__, str(err)[:200].replace("\n", " "))
    raise SystemExit(1)

text = result["final_md"]
Path("outputs").mkdir(exist_ok=True)
Path("outputs/latest_blog.md").write_text(text, encoding="utf-8")

print("Mode:", result.get("mode"), "| evidence:", len(result.get("evidence", [])))
print("Sections:", len(result["sections"]), "| Words:", len(text.split()))

# headings sirf code block ke bahar (code ke # comments chhod do)
in_code = False
for line in text.splitlines():
    if line.startswith("```"):
        in_code = not in_code
    elif (not in_code) and line.startswith("#"):
        print(line)

# References section ki lines
if "## References" in text:
    print(text.split("## References")[1].strip())
else:
    print("No references section")
