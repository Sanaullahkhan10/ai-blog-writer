# orchestrator.py - blog ka outline (Plan) banata hai
from blog_agent.citations import format_evidence
from blog_agent.config import MAX_SECTIONS
from blog_agent.llm import get_llm
from blog_agent.schemas import Plan
from blog_agent.state import State


def orchestrator_node(state: State) -> dict:
    topic = state["topic"]
    evidence = state.get("evidence", [])

    planner = get_llm(temperature=0.3).with_structured_output(Plan)

    prompt = (
        "You are a senior technical writer planning a blog post.\n"
        "Topic: " + topic + "\n"
    )
    # Sources hon to outline unke facts ke mutabiq banao
    if len(evidence) > 0:
        prompt = prompt + "Sources found (plan sections that fit these facts):\n"
        prompt = prompt + format_evidence(evidence) + "\n"

    prompt = prompt + (
        "Create an outline with exactly " + str(MAX_SECTIONS) + " sections.\n"
        "Audience: beginner developers. Tone: clear and practical.\n"
        "Order: introduction, core concepts, how it works, a small example or key updates, summary.\n"
        "For every section give: a title, a one-line goal, 2 to 4 bullet points, "
        "target_words between 120 and 180, needs_code true only if code really helps, "
        "and needs_citations true only if the section relies on the sources above.\n"
    )
    plan = planner.invoke(prompt)

    # LLM ki ginti par bharosa nahi: extra sections kaato aur ids dobara lagao
    numbered_tasks = []
    number = 1
    for task in plan.tasks[:MAX_SECTIONS]:
        task.id = number
        numbered_tasks.append(task)
        number = number + 1
    plan.tasks = numbered_tasks

    return {"plan": plan}
