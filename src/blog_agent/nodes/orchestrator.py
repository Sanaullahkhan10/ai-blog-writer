# orchestrator.py - blog ka outline (Plan) banata hai
from blog_agent.config import MAX_SECTIONS
from blog_agent.llm import get_llm
from blog_agent.schemas import Plan
from blog_agent.state import State


def orchestrator_node(state: State) -> dict:
    topic = state["topic"]

    # LLM ko Plan ka form dete hain, wo usi shape mein bharta hai
    planner = get_llm(temperature=0.3).with_structured_output(Plan)

    prompt = (
        "You are a senior technical writer planning a blog post.\n"
        "Topic: " + topic + "\n"
        "Create an outline with exactly " + str(MAX_SECTIONS) + " sections.\n"
        "Audience: beginner developers. Tone: clear and practical.\n"
        "Order: introduction, core concepts, how it works, a small example, summary.\n"
        "For every section give: a title, a one-line goal, 2 to 4 bullet points, "
        "target_words between 120 and 180, needs_code true only if code really helps, "
        "and needs_citations false.\n"
    )
    plan = planner.invoke(prompt)

    # LLM ki ginti par bharosa nahi: extra sections kaato aur ids 1,2,3... dobara lagao
    numbered_tasks = []
    number = 1
    for task in plan.tasks[:MAX_SECTIONS]:
        task.id = number
        numbered_tasks.append(task)
        number = number + 1
    plan.tasks = numbered_tasks

    return {"plan": plan}
