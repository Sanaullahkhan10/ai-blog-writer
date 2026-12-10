# reducer.py - sab sections ko ek blog mein jodta hai
from blog_agent.citations import build_references, strip_invalid
from blog_agent.state import State


def reducer_node(state: State) -> dict:
    plan = state["plan"]
    evidence = state.get("evidence", [])

    # (id, text) tuples id ke hisaab se sahi tarteeb mein
    ordered_sections = sorted(state["sections"])

    parts = ["# " + plan.blog_title]
    for section_id, text in ordered_sections:
        parts.append(text.strip())
    merged = "\n\n".join(parts) + "\n"

    # Jaali citations hatao, phir sirf asli cited sources ki References lagao
    merged = strip_invalid(merged, len(evidence))
    references = build_references(merged, evidence)
    if references != "":
        merged = merged + "\n" + references

    return {"merged_md": merged, "final_md": merged}
