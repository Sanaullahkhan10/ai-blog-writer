# test_runs.py - run folders, list aur ZIP ke tests
import io
import zipfile
from datetime import datetime

from blog_agent.runs import create_run_dir, list_runs, make_zip, slugify, write_meta


def test_slugify():
    assert slugify("What is LangGraph?") == "what-is-langgraph"
    assert slugify("!!!") == "blog"
    assert len(slugify("a" * 100)) <= 40


def test_run_dir_name(tmp_path):
    run_dir = create_run_dir("Hello World", base=tmp_path, now=datetime(2026, 12, 10, 10, 15, 0))
    assert run_dir.name == "20261210_101500_hello-world"
    assert (run_dir / "images").is_dir()


def test_list_runs_newest_first_and_skips_no_meta(tmp_path):
    older = create_run_dir("First", base=tmp_path, now=datetime(2026, 12, 1, 9, 0, 0))
    newer = create_run_dir("Second", base=tmp_path, now=datetime(2026, 12, 2, 9, 0, 0))
    create_run_dir("No meta", base=tmp_path, now=datetime(2026, 12, 3, 9, 0, 0))
    write_meta(older, "First", "T1")
    write_meta(newer, "Second", "T2")
    runs = list_runs(base=tmp_path)
    assert len(runs) == 2
    assert runs[0]["topic"] == "Second"
    assert runs[1]["topic"] == "First"


def test_make_zip_contents(tmp_path):
    run_dir = create_run_dir("Zip", base=tmp_path, now=datetime(2026, 12, 10, 10, 0, 0))
    (run_dir / "latest_blog.md").write_text("# T", encoding="utf-8")
    (run_dir / "images" / "image_1.png").write_bytes(b"fake")
    names = zipfile.ZipFile(io.BytesIO(make_zip(run_dir))).namelist()
    assert "blog.md" in names
    assert "images/image_1.png" in names
