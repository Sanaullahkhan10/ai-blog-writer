# images.py - placeholders lagana aur images embed karna
from pathlib import Path

from blog_agent.schemas import ImageSpec


def find_heading(lines, wanted):
    # "## " heading dhoondta hai (code block ki lines chhod kar); nahi mila to -1
    clean = wanted.strip().lstrip("#").strip().lower()
    if clean == "" or clean == "references":
        return -1
    in_code = False
    for index in range(len(lines)):
        line = lines[index]
        if line.startswith("```"):
            in_code = not in_code
        elif (not in_code) and line.startswith("## "):
            if line[3:].strip().lower() == clean:
                return index
    return -1


def place_images(md, ideas):
    # Har idea ke heading ke baad [[IMAGE_n]] lagao; numbering sirf mile hue headings ki
    lines = md.split("\n")
    specs = []
    for idea in ideas:
        index = find_heading(lines, idea.after_heading)
        if index == -1:
            continue
        number = len(specs) + 1
        spec = ImageSpec(
            placeholder="[[IMAGE_" + str(number) + "]]",
            filename="image_" + str(number) + ".png",
            alt=idea.alt,
            caption=idea.caption,
            prompt=idea.prompt,
        )
        lines.insert(index + 1, "")
        lines.insert(index + 2, spec.placeholder)
        specs.append(spec)
    return "\n".join(lines), specs


def embed_images(md, specs, images_dir):
    # File maujood ho to markdown image, warna placeholder hata do
    result = md
    found = 0
    for spec in specs:
        image_path = Path(images_dir) / spec.filename
        if image_path.exists():
            safe_alt = spec.alt.replace("[", "(").replace("]", ")")
            block = "![" + safe_alt + "](images/" + spec.filename + ")\n\n*" + spec.caption.strip() + "*"
            result = result.replace(spec.placeholder, block)
            found = found + 1
        else:
            result = result.replace(spec.placeholder, "")
    # Placeholder hatne se bani extra khali lines saaf karo
    while "\n\n\n" in result:
        result = result.replace("\n\n\n", "\n\n")
    return result, found
