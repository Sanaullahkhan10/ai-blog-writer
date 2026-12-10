# worker.py - ek task (section) likhta hai
from blog_agent.citations import format_evidence
from blog_agent.llm import get_llm


def worker_node(payload: dict) -> dict:
    task = payload["task"]
    plan = payload["plan"]
    evidence = payload.get("evidence", [])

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
        "Do not write a References section.\n"
    )

    if len(evidence) > 0:
        prompt = prompt + (
            "Numbered sources:\n" + format_evidence(evidence) + "\n"
            "Citation rules: for claims about versions, dates, releases, numbers or "
            "quotes, use ONLY these sources and cite them as [n] right after the claim. "
            "Never invent a source number, a URL or a statistic. "
            "If the sources do not cover a point, say it in general terms without a citation.\n"
        )
    else:
        prompt = prompt + (
            "No sources are provided. Write from general knowledge. "
            "Do not add citations, links or [n] markers. Do not invent statistics.\n"
        )

    if task.needs_code:
        prompt = prompt + "Include one short Python code block.\n"

    reply = get_llm(temperature=0.5).invoke(prompt)
    return {"sections": [(task.id, str(reply.text))]}
