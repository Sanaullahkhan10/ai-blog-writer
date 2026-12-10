# test_images.py - image helpers ke offline tests
from blog_agent.images import embed_images, find_heading, place_images
from blog_agent.schemas import ImageIdea

SAMPLE = "# Title\n\n## Intro\n\ntext\n\n## Core Concepts\n\nmore\n"


def make_idea(heading):
    return ImageIdea(after_heading=heading, alt="alt [x]", caption="cap", prompt="draw")


def test_find_heading_is_forgiving():
    lines = SAMPLE.split("\n")
    assert find_heading(lines, "## core concepts ") == 6
    assert find_heading(lines, "Missing") == -1
    assert find_heading(lines, "References") == -1


def test_place_images_numbers_only_found():
    ideas = [make_idea("Missing"), make_idea("Intro"), make_idea("Core Concepts")]
    new_md, specs = place_images(SAMPLE, ideas)
    assert len(specs) == 2
    assert specs[0].placeholder == "[[IMAGE_1]]"
    assert specs[1].filename == "image_2.png"
    assert "## Intro\n\n[[IMAGE_1]]" in new_md


def test_embed_existing_and_missing(tmp_path):
    new_md, specs = place_images(SAMPLE, [make_idea("Intro"), make_idea("Core Concepts")])
    # sirf pehli image ki file banao (tmp_path = temporary folder)
    (tmp_path / "image_1.png").write_bytes(b"fake")
    final_md, found = embed_images(new_md, specs, tmp_path)
    assert found == 1
    assert "![alt (x)](images/image_1.png)" in final_md
    assert "[[IMAGE_2]]" not in final_md
    assert "\n\n\n" not in final_md
