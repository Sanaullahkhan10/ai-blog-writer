# render.py - markdown ko text aur local images ke tukdon mein todta hai
IMAGE_MARK = "](images/"


def split_markdown(md):
    # Result: [("text", "..."), ("image", alt, filename), ...]
    parts = []
    buffer = []
    for line in md.split("\n"):
        stripped = line.strip()
        is_image = stripped.startswith("![") and IMAGE_MARK in stripped and stripped.endswith(")")
        if is_image:
            if len(buffer) > 0:
                parts.append(("text", "\n".join(buffer)))
                buffer = []
            mark_at = stripped.index(IMAGE_MARK)
            alt = stripped[2:mark_at]
            filename = stripped[mark_at + len(IMAGE_MARK):-1]
            parts.append(("image", alt, filename))
        else:
            buffer.append(line)
    if len(buffer) > 0:
        parts.append(("text", "\n".join(buffer)))
    return parts
