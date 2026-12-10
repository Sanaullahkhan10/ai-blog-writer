# image_generate.py - planned images ko automatically generate karke save karta hai
import io
from pathlib import Path

from blog_agent.config import OUTPUT_DIR
from blog_agent.image_gen import generate_image
from blog_agent.image_upload import save_as_png
from blog_agent.state import State


def image_generate_node(state: State) -> dict:
    specs = state.get("image_specs", [])
    images_dir = state.get("images_dir")
    if images_dir is None:
        images_dir = str(Path(OUTPUT_DIR) / "images")

    log = []
    for spec in specs:
        dest = Path(images_dir) / spec.filename
        # file pehle se maujood ho to dobara generate nahi karte
        if dest.exists():
            log.append(spec.filename + ": already exists")
            continue
        try:
            data, provider = generate_image(spec.prompt)
            # PNG mein badal kar save (PIL data ko verify bhi kar leta hai)
            save_as_png(io.BytesIO(data), dest)
            log.append(spec.filename + ": " + provider)
        except Exception as err:
            # Ek image fail ho to blog phir bhi banega (finalize placeholder hata dega)
            log.append(spec.filename + ": FAILED " + str(err)[:120])
    return {"image_log": log}
