# check_keys.py - test karta hai ke Gemini aur Tavily ki keys kaam kar rahi hain
import json
import os
import urllib.request

from dotenv import load_dotenv
from tavily import TavilyClient

# .env file se keys memory mein load karo
load_dotenv()
google_key = os.getenv("GOOGLE_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")

# Key ki value kabhi print nahi karte, sirf missing hai ya nahi
if not google_key or not tavily_key:
    print("ERROR: .env mein koi key missing hai")
    raise SystemExit(1)

# ---------- Test 1: Gemini key ----------
# Google se poochte hain: "Mere liye kaun se models available hain?"
url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=100"
request = urllib.request.Request(url, headers={"x-goog-api-key": google_key})

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
except Exception as err:
    # Sirf error ka type aur code dikhao, taake koi secret leak na ho
    print("Gemini FAIL:", type(err).__name__, getattr(err, "code", ""))
    raise SystemExit(1)

models = data.get("models", [])
print("Gemini key OK. Total models:", len(models))

# Sirf Flash text models dikhao (maximum 15), image/audio wale chhod do
shown = 0
for model in models:
    name = model.get("name", "")
    methods = model.get("supportedGenerationMethods", [])
    if "flash" not in name:
        continue
    if "generateContent" not in methods:
        continue
    if "image" in name or "tts" in name or "live" in name or "audio" in name:
        continue
    if shown < 15:
        print("  ", name)
        shown = shown + 1

# ---------- Test 2: Tavily key ----------
# Ek chhoti search (basic search = 1 credit)
client = TavilyClient(api_key=tavily_key)
try:
    result = client.search(query="LangGraph", max_results=1)
except Exception as err:
    print("Tavily FAIL:", type(err).__name__)
    raise SystemExit(1)

print("Tavily key OK. Results:", len(result.get("results", [])))
