# llm.py - poora project yahin se LLM leta hai
from langchain_google_genai import ChatGoogleGenerativeAI

from blog_agent.config import get_model_name, require_keys


def get_llm(temperature=0.2):
    # Pehle keys check, phir model banao
    require_keys()
    # timeout 90s aur 2 retries: free tier kabhi slow hota hai (pehle 504 aaya tha)
    return ChatGoogleGenerativeAI(
        model=get_model_name(),
        temperature=temperature,
        timeout=90,
        max_retries=2,
    )
