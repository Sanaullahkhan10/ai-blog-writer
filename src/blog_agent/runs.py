# runs.py - har run ka apna folder, past runs ki list, aur ZIP export
import io
import json
import zipfile
from datetime import datetime
from pathlib import Path

from blog_agent.config import OUTPUT_DIR


def runs_base():
    return Path(OUTPUT_DIR) / "runs"


def slugify(text):
    # Topic ko folder-safe naam banao: "What is LangGraph?" -> "what-is-langgraph"
    slug = ""
    last_was_dash = False
    for char in text.lower():
        if char.isascii() and char.isalnum():
            slug = slug + char
            last_was_dash = False
        elif not last_was_dash:
            slug = slug + "-"
            last_was_dash = True
    slug = slug.strip("-")
    if slug == "":
        return "blog"
    return slug[:40].strip("-")


def create_run_dir(topic, base=None, now=None):
    if base is None:
        base = runs_base()
    if now is None:
        now = datetime.now()
    # Naam mein timestamp pehle: sort karne par newest sabse upar
    name = now.strftime("%Y%m%d_%H%M%S") + "_" + slugify(topic)
    run_dir = Path(base) / name
    (run_dir / "images").mkdir(parents=True, exist_ok=True)
    return run_dir


def write_meta(run_dir, topic, title):
    meta = {"topic": topic, "title": title, "created": datetime.now().isoformat(timespec="seconds")}
    (Path(run_dir) / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def list_runs(base=None):
    # Past runs, newest pehle; jis folder mein meta.json nahi wo chhod do
    if base is None:
        base = runs_base()
    base = Path(base)
    runs = []
    if not base.exists():
        return runs
    for folder in sorted(base.iterdir(), reverse=True):
        meta_path = folder / "meta.json"
        if folder.is_dir() and meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            meta["folder"] = folder.name
            runs.append(meta)
    return runs


def make_zip(run_dir):
    # blog.md + images/ ko ZIP bytes mein badlo (UI ka download button yahi lega)
    run_dir = Path(run_dir)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(run_dir / "latest_blog.md", "blog.md")
        images_dir = run_dir / "images"
        if images_dir.exists():
            for path in sorted(images_dir.iterdir()):
                if path.is_file():
                    archive.write(path, "images/" + path.name)
    return buffer.getvalue()
