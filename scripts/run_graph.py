# run_graph.py - poora graph chalata hai aur outputs folder mein files save karta hai
import sys

from blog_agent.artifacts import save_run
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

save_run(result)

text = result["final_md"]
print("Mode:", result.get("mode"), "| evidence:", len(result.get("evidence", [])))
print("Sections:", len(result["sections"]), "| Words:", len(text.split()))

# har placeholder kis heading ke baad laga
specs = result.get("image_specs", [])
print("Images planned:", len(specs))
print("Image log:", result.get("image_log"))
last_heading = ""
for line in result.get("md_with_placeholders", "").splitlines():
    if line.startswith("## "):
        last_heading = line
    if line.startswith("[[IMAGE_"):
        print("  ", line, "<- after", last_heading)
for spec in specs:
    print("  ", spec.filename, "|", spec.prompt[:90])
