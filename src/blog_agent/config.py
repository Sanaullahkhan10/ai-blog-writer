# config.py - project ki settings aur keys ek hi jagah
import os
from dotenv import load_dotenv

# .env file ki values memory mein aa jati hain
load_dotenv()

# Default model; .env mein GEMINI_MODEL likh kar badal sakte ho
DEFAULT_MODEL = "gemini-flash-lite-latest"


def get_model_name():
    # os.getenv(naam, default): .env mein ho to wo, warna default
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL)


def require_keys():
    # Dono keys check karo, missing ho to saaf error do
    for key_name in ["GOOGLE_API_KEY", "TAVILY_API_KEY"]:
        if not os.getenv(key_name):
            raise RuntimeError(key_name + " missing hai, .env check karo")

# Abhi 5 sections (free tier ki rate limit ka khayal); baad mein 9 tak badhayenge
MAX_SECTIONS = 5

# Ek blog mein zyada se zyada images (manual generation ke liye 2)
MAX_IMAGES = 2

# Generated files yahan jati hain; images outputs/images/ mein
OUTPUT_DIR = "outputs"
