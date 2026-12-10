# reducer.py - sab sections ko ek blog mein jodta hai
from blog_agent.state import State


def reducer_node(state: State) -> dict:
    plan = state["plan"]

    # sorted(): (id, text) tuples id ke hisaab se sahi tarteeb mein aa jate hain
    ordered_sections = sorted(state["sections"])

    parts = ["# " + plan.blog_title]
    for section_id, text in ordered_sections:
        parts.append(text.strip())

    merged = "\n\n".join(parts) + "\n"
    return {"merged_md": merged, "final_md": merged}
