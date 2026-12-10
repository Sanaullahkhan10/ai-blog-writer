# artifacts.py - run ki files save karna aur baad mein images dobara embed karna
import json
from pathlib import Path

from blog_agent.config import OUTPUT_DIR
from blog_agent.images import embed_images
from blog_agent.schemas import ImageSpec


def save_run(result, out_dir=OUTPUT_DIR):
    out = Path(out_dir)
    (out / "images").mkdir(parents=True, exist_ok=True)

    specs = result.get("image_specs", [])
    placeholder_md = result.get("md_with_placeholders", result["final_md"])

    (out / "latest_blog.md").write_text(result["final_md"], encoding="utf-8")
    (out / "latest_blog_with_placeholders.md").write_text(placeholder_md, encoding="utf-8")

    # specs ko JSON mein rakho taake images baad mein jodi ja sakein
    spec_dicts = []
    for spec in specs:
        spec_dicts.append(spec.model_dump())
    (out / "latest_images.json").write_text(json.dumps(spec_dicts, indent=2), encoding="utf-8")

    # Prompts file: manual image generation ke liye
    lines = ["# Image prompts", ""]
    lines.append("Paste each prompt into Gemini and save the image under outputs/images/ with the filename shown.")
    lines.append("")
    for spec in specs:
        lines.append("## " + spec.filename)
        lines.append("")
        lines.append("Prompt: " + spec.prompt)
        lines.append("")
    (out / "image_prompts.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "image_log.txt").write_text("\n".join(result.get("image_log", [])), encoding="utf-8")


def reembed(out_dir=OUTPUT_DIR):
    # Saved placeholders wale blog mein, jo images ab maujood hain, unhein jodo
    out = Path(out_dir)
    placeholder_md = (out / "latest_blog_with_placeholders.md").read_text(encoding="utf-8")
    raw = json.loads((out / "latest_images.json").read_text(encoding="utf-8"))
    specs = []
    for item in raw:
        specs.append(ImageSpec(**item))
    final_md, found = embed_images(placeholder_md, specs, out / "images")
    (out / "latest_blog.md").write_text(final_md, encoding="utf-8")
    return found, len(specs)
