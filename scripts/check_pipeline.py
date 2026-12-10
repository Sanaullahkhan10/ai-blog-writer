# check_pipeline.py - backend ko UI ki tarah chalata hai: progress, run folder, ZIP
import io
import zipfile

from blog_agent.artifacts import save_run
from blog_agent.pipeline import NODE_LABELS, run_with_progress
from blog_agent.runs import create_run_dir, list_runs, make_zip, write_meta

topic = "What is a Python list and how does it work?"
final_state = None
try:
    for kind, payload in run_with_progress(topic):
        if kind == "progress":
            print("  step:", payload, "-", NODE_LABELS.get(payload, payload))
        else:
            final_state = payload
except Exception as err:
    print("FAIL:", type(err).__name__, str(err)[:200].replace("\n", " "))
    raise SystemExit(1)

run_dir = create_run_dir(topic)
save_run(final_state, run_dir)
write_meta(run_dir, topic, final_state["plan"].blog_title)

print("Mode:", final_state.get("mode"), "| evidence:", len(final_state.get("evidence", [])))
print("Sections:", len(final_state["sections"]), "| Words:", len(final_state["final_md"].split()))
print("Run folder:", run_dir.name)
print("ZIP files:", zipfile.ZipFile(io.BytesIO(make_zip(run_dir))).namelist())
print("Past runs:", len(list_runs()))
