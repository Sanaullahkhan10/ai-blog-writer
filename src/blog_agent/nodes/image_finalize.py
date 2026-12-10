# image_finalize.py - jin images ki file maujood hai unhein blog mein jodta hai
from pathlib import Path

from blog_agent.config import OUTPUT_DIR
from blog_agent.images import embed_images
from blog_agent.state import State


def image_finalize_node(state: State) -> dict:
    md = state.get("md_with_placeholders", state["merged_md"])
    specs = state.get("image_specs", [])
    images_dir = state.get("images_dir")
    if images_dir is None:
        images_dir = str(Path(OUTPUT_DIR) / "images")
    final_md, found = embed_images(md, specs, images_dir)
    return {"final_md": final_md}
