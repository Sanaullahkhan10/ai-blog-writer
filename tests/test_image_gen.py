# test_image_gen.py - provider fallback aur image_generate node ke tests
import io

import pytest
from PIL import Image

from blog_agent import image_gen
from blog_agent.nodes import image_generate as node_module
from blog_agent.nodes.image_generate import image_generate_node
from blog_agent.schemas import ImageSpec


def make_png_bytes():
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(buffer, "PNG")
    return buffer.getvalue()


def make_spec():
    return ImageSpec(placeholder="[[IMAGE_1]]", filename="image_1.png", alt="a", caption="c", prompt="draw")


def test_falls_back_to_second_provider(monkeypatch):
    def bad(prompt):
        raise RuntimeError("boom")

    def good(prompt):
        return b"data"

    monkeypatch.setattr(image_gen, "PROVIDERS", [("first", bad), ("second", good)])
    assert image_gen.generate_image("x") == (b"data", "second")


def test_all_providers_fail(monkeypatch):
    def bad(prompt):
        raise RuntimeError("boom")

    monkeypatch.setattr(image_gen, "PROVIDERS", [("first", bad), ("second", bad)])
    with pytest.raises(RuntimeError):
        image_gen.generate_image("x")


def test_node_saves_png(tmp_path, monkeypatch):
    monkeypatch.setattr(node_module, "generate_image", lambda prompt: (make_png_bytes(), "fake"))
    result = image_generate_node({"image_specs": [make_spec()], "images_dir": str(tmp_path)})
    assert (tmp_path / "image_1.png").exists()
    assert "fake" in result["image_log"][0]


def test_node_failure_does_not_crash(tmp_path, monkeypatch):
    def broken(prompt):
        raise RuntimeError("all down")

    monkeypatch.setattr(node_module, "generate_image", broken)
    result = image_generate_node({"image_specs": [make_spec()], "images_dir": str(tmp_path)})
    assert not (tmp_path / "image_1.png").exists()
    assert "FAILED" in result["image_log"][0]


def test_node_skips_existing_file(tmp_path, monkeypatch):
    def must_not_call(prompt):
        raise AssertionError("generate nahi hona chahiye tha")

    monkeypatch.setattr(node_module, "generate_image", must_not_call)
    (tmp_path / "image_1.png").write_bytes(b"old")
    result = image_generate_node({"image_specs": [make_spec()], "images_dir": str(tmp_path)})
    assert "already exists" in result["image_log"][0]


class FakeResponse:
    # Nakli HTTP jawab: fail=True ho to raise_for_status error deta hai
    def __init__(self, fail):
        self.fail = fail
        self.status_code = 500 if fail else 200
        self.text = ""

    def raise_for_status(self):
        if self.fail:
            raise RuntimeError("server error")

    def json(self):
        # "ZGF0YQ==" = base64 of "data"
        return {"result": {"image": "ZGF0YQ=="}}


def test_cloudflare_retries_then_succeeds(monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "acc")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "tok")
    monkeypatch.setattr(image_gen.time, "sleep", lambda seconds: None)
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(1)
        # pehli 2 koshishen fail, teesri theek
        return FakeResponse(len(calls) < 3)

    monkeypatch.setattr(image_gen.requests, "post", fake_post)
    assert image_gen.cloudflare_image("draw") == b"data"
    assert len(calls) == 3


def test_cloudflare_gives_up_after_three_tries(monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "acc")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "tok")
    monkeypatch.setattr(image_gen.time, "sleep", lambda seconds: None)
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(1)
        return FakeResponse(True)

    monkeypatch.setattr(image_gen.requests, "post", fake_post)
    with pytest.raises(RuntimeError):
        image_gen.cloudflare_image("draw")
    assert len(calls) == 3


def test_pollinations_is_not_default():
    names = []
    for name, func in image_gen.PROVIDERS:
        names.append(name)
    assert names == ["cloudflare"]
