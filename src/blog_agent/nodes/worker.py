# worker.py - ek task (section) likhta hai
from blog_agent.llm import get_llm


def worker_node(payload: dict) -> dict:
    # payload mein sirf is worker ka task aur plan aata hai (Send API se)
    task = payload["task"]
    plan = payload["plan"]

    # bullets ko ek text block mein jodo
    bullets_text = ""
    for bullet in task.bullets:
        bullets_text = bullets_text + "- " + bullet + "\n"

    prompt = (
        "Write ONE section of a technical blog in Markdown.\n"
        "Blog title: " + plan.blog_title + "\n"
        "Audience: " + plan.audience + ". Tone: " + plan.tone + ".\n"
        "Section title: " + task.title + "\n"
        "Goal: " + task.goal + "\n"
        "Key points:\n" + bullets_text +
        "Target length: about " + str(task.target_words) + " words.\n"
        "Rules: start with the heading '## " + task.title + "'. "
        "Do not write a blog-level introduction or conclusion. "
        "Do not invent statistics or links.\n"
    )
    if task.needs_code:
        prompt = prompt + "Include one short Python code block.\n"

    reply = get_llm(temperature=0.5).invoke(prompt)

    # (id, text): reducer baad mein id se sahi tarteeb banayega
    return {"sections": [(task.id, str(reply.text))]}
