# test_render_upload_app.py - render, upload aur app ke offline tests
import io
from pathlib import Path

from PIL import Image
from streamlit.testing.v1 import AppTest

from blog_agent.image_upload import save_as_png
from blog_agent.render import split_markdown


def test_split_markdown_text_and_image():
    md = "intro\n\n![Diagram](images/image_1.png)\n\n*cap*\n"
    parts = split_markdown(md)
    assert parts[0][0] == "text"
    assert parts[1] == ("image", "Diagram", "image_1.png")
    assert "*cap*" in parts[2][1]


def test_split_markdown_without_images():
    assert split_markdown("just text") == [("text", "just text")]


def test_save_as_png_converts_jpeg(tmp_path):
    buffer = io.BytesIO()
    Image.new("RGB", (4, 4), "white").save(buffer, "JPEG")
    buffer.seek(0)
    dest = tmp_path / "images" / "image_1.png"
    save_as_png(buffer, dest)
    assert dest.exists()
    assert Image.open(dest).format == "PNG"


def test_app_starts_without_error():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    assert not at.exception
    assert at.title[0].value == "AI Blog Writer"
