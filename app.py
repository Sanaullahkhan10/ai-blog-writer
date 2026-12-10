# app.py - Streamlit UI: blog banao, past blogs dekho, images jodo, ZIP download karo
import json

import streamlit as st

from blog_agent.artifacts import reembed, save_run
from blog_agent.image_upload import save_as_png
from blog_agent.pipeline import NODE_LABELS, run_with_progress
from blog_agent.render import split_markdown
from blog_agent.runs import create_run_dir, list_runs, make_zip, runs_base, write_meta

st.set_page_config(page_title="AI Blog Writer", layout="wide")
st.title("AI Blog Writer")

# ---------- past runs aur current selection ----------
runs = list_runs()
if "current_run" not in st.session_state:
    # pehli baar: sabse naya blog (list_runs newest pehle deta hai)
    st.session_state["current_run"] = ""
    if len(runs) > 0:
        st.session_state["current_run"] = runs[0]["folder"]

labels = {}
names = []
for run in runs:
    names.append(run["folder"])
    labels[run["folder"]] = run["title"]


def run_label(name):
    return labels.get(name, name)


with st.sidebar:
    st.header("Past blogs")
    if len(names) == 0:
        st.caption("Abhi koi blog nahi")
    else:
        index = 0
        if st.session_state["current_run"] in names:
            index = names.index(st.session_state["current_run"])
        picked = st.selectbox("Select a blog", names, index=index, format_func=run_label)
        st.session_state["current_run"] = picked

# pichle action ka message (rerun ke baad dikhane ke liye)
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def generate(topic):
    run_dir = create_run_dir(topic)
    final_state = None
    with st.status("Generating blog...", expanded=True) as status:
        try:
            for kind, payload in run_with_progress(topic, str(run_dir / "images")):
                if kind == "progress":
                    status.write(NODE_LABELS.get(payload, payload))
                else:
                    final_state = payload
        except Exception as err:
            status.update(label="Failed", state="error")
            st.error(type(err).__name__ + ": " + str(err)[:300])
            return

        save_run(final_state, run_dir)
        write_meta(run_dir, topic, final_state["plan"].blog_title)
        status.update(label="Done", state="complete")
    st.session_state["current_run"] = run_dir.name
    st.rerun()


def show_blog(run_dir):
    md = (run_dir / "latest_blog.md").read_text(encoding="utf-8")
    for part in split_markdown(md):
        if part[0] == "text":
            st.markdown(part[1])
        else:
            image_path = run_dir / "images" / part[2]
            if image_path.exists():
                st.image(str(image_path))


def show_images(run_dir):
    specs_path = run_dir / "latest_images.json"
    specs = []
    if specs_path.exists():
        specs = json.loads(specs_path.read_text(encoding="utf-8"))
    if len(specs) == 0:
        st.info("Is blog mein koi image planned nahi.")
        return
    st.caption("Images auto-generate hoti hain. Pasand na ho to apni image upload karke replace karo.")
    uploads = {}
    for spec in specs:
        st.markdown("**" + spec["filename"] + "**: " + spec["alt"])
        st.code(spec["prompt"], language=None)
        key = "upload_" + run_dir.name + "_" + spec["filename"]
        uploads[spec["filename"]] = st.file_uploader(
            "Upload for " + spec["filename"], type=["png", "jpg", "jpeg", "webp"], key=key
        )
    if st.button("Save images and rebuild blog"):
        saved = 0
        for filename in uploads:
            uploaded = uploads[filename]
            if uploaded is not None:
                save_as_png(uploaded, run_dir / "images" / filename)
                saved = saved + 1
        reembed(run_dir)
        st.session_state["flash"] = str(saved) + " image(s) saved, blog rebuilt."
        st.rerun()


# ---------- main page ----------
topic = st.text_input("Blog topic", placeholder="e.g. What is a Python list and how does it work?")
if st.button("Generate blog", type="primary"):
    if topic.strip() == "":
        st.warning("Pehle topic likho.")
    else:
        generate(topic.strip())

current = st.session_state["current_run"]
run_dir = runs_base() / current
if current != "" and (run_dir / "latest_blog.md").exists():
    st.download_button(
        "Download ZIP (blog + images)",
        data=make_zip(run_dir),
        file_name=current + ".zip",
        mime="application/zip",
    )
    blog_tab, image_tab = st.tabs(["Blog", "Images"])
    with blog_tab:
        show_blog(run_dir)
    with image_tab:
        show_images(run_dir)
else:
    st.info("Topic likho aur Generate dabao.")
