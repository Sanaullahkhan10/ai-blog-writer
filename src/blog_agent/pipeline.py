# pipeline.py - graph chalata hai aur har step ki progress deta hai (UI ke liye)
from blog_agent.graph import build_graph

# UI mein dikhane ke liye labels
NODE_LABELS = {
    "router": "Deciding if research is needed",
    "research": "Searching the web",
    "orchestrator": "Planning the outline",
    "worker": "Writing a section",
    "reducer": "Merging sections and adding references",
    "image_planner": "Planning images",
    "image_generate": "Generating images (FLUX)",
    "image_finalize": "Embedding images",
}


def merge_update(state, update):
    # Har node ka update state mein milao; sections jodte hain, baaki overwrite
    for key in update:
        if key == "sections":
            state["sections"] = state.get("sections", []) + update["sections"]
        else:
            state[key] = update[key]
    return state


def run_with_progress(topic, images_dir=None):
    # Generator: ("progress", node_naam) har step par, aakhir mein ("done", poori_state)
    graph = build_graph()
    start_input = {"topic": topic, "sections": []}
    # images_dir: images kis folder mein save hon (UI run folder deta hai)
    if images_dir is not None:
        start_input["images_dir"] = str(images_dir)
    state = dict(start_input)
    for chunk in graph.stream(start_input, config={"max_concurrency": 3}, stream_mode="updates"):
        for node_name in chunk:
            update = chunk[node_name]
            if isinstance(update, dict):
                merge_update(state, update)
            yield ("progress", node_name)
    yield ("done", state)
