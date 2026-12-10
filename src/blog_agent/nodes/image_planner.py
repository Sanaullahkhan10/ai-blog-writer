# image_planner.py - image ideas banata hai aur placeholders lagata hai
from blog_agent.config import MAX_IMAGES
from blog_agent.images import place_images
from blog_agent.llm import get_llm
from blog_agent.schemas import ImageIdeas
from blog_agent.state import State


def list_headings(md):
    # Blog ke "## " headings (References chhod kar)
    headings = []
    for line in md.split("\n"):
        if line.startswith("## ") and line.strip() != "## References":
            headings.append(line[3:].strip())
    return headings


def image_planner_node(state: State) -> dict:
    merged = state["merged_md"]
    headings = list_headings(merged)

    planner = get_llm(temperature=0.3).with_structured_output(ImageIdeas)
    prompt = (
        "You plan illustrations for a technical blog post.\n"
        "Suggest at most " + str(MAX_IMAGES) + " images that explain a concept "
        "(a diagram or flow), not decoration. Skip the summary section.\n"
        "after_heading must be copied EXACTLY from this list:\n- " + "\n- ".join(headings) + "\n"
        "alt: short description. caption: one sentence.\n"
        "prompt: English prompt for an AI image tool: a clean flat diagram on a white "
        "background using only simple shapes and arrows, with NO text, letters or numbers (AI models misspell text), no logos, no real people.\n"
        "Blog:\n" + merged
    )
    ideas = planner.invoke(prompt).images[:MAX_IMAGES]

    new_md, specs = place_images(merged, ideas)
    return {"md_with_placeholders": new_md, "image_specs": specs}
