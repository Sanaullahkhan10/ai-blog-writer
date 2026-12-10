# check_models.py - kaun sa Gemini model aapki free key par chal raha hai
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# .env se GOOGLE_API_KEY memory mein aa jati hai
load_dotenv()

# Ye models ek ek karke try karenge (sab aapki list mein the)
candidates = [
    "gemini-flash-latest",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-flash-lite-latest",
]

for name in candidates:
    print("Testing:", name)
    try:
        # temperature 0 = stable jawab, timeout 30 second, sirf 1 retry
        llm = ChatGoogleGenerativeAI(model=name, temperature=0, timeout=30, max_retries=1)
        reply = llm.invoke("Reply with exactly one word: OK")
        print("   WORKS ->", str(reply.content)[:60])
    except Exception as err:
        # Sirf error ka type aur chhota sa message dikhao
        print("   FAIL ->", type(err).__name__, str(err)[:120].replace("\n", " "))
