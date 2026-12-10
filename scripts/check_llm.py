# check_llm.py - llm factory aur structured output ka test
from pydantic import BaseModel, Field

from blog_agent.config import get_model_name
from blog_agent.llm import get_llm


# Schema: LLM se hum data isi shape mein maangenge
class Outline(BaseModel):
    title: str = Field(description="Blog ka title")
    sections: list[str] = Field(description="Exactly 3 section headings")


print("Model:", get_model_name())

try:
    llm = get_llm()

    # Test 1: normal reply; .text se sirf text milta hai
    reply = llm.invoke("Reply with exactly one word: OK")
    print("Plain text:", str(reply.text))

    # Test 2: structured output (Pydantic object wapas aata hai)
    structured_llm = llm.with_structured_output(Outline)
    result = structured_llm.invoke("Plan a short blog about what LangGraph is.")
    print("Title:", result.title)
    for heading in result.sections:
        print("  -", heading)
except Exception as err:
    print("FAIL:", type(err).__name__, str(err)[:150].replace("\n", " "))
