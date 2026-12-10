# image_gen.py - free image generation: Cloudflare FLUX (retry ke saath)
import base64
import os
import time
from urllib.parse import quote

import requests
from dotenv import load_dotenv

# .env se keys load karo
load_dotenv()

# Cloudflare par kitni koshishen (temporary error ho to dobara try)
CLOUDFLARE_TRIES = 3


def short_error(err):
    # Error ka type, HTTP status aur Cloudflare ka chhota error message (token isme nahi hota)
    status = ""
    detail = ""
    response = getattr(err, "response", None)
    if response is not None:
        status = str(response.status_code)
        detail = response.text[:100].replace("\n", " ")
    return type(err).__name__ + " " + status + " " + detail


def cloudflare_image(prompt):
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    token = os.getenv("CLOUDFLARE_API_TOKEN")
    if not account_id or not token:
        raise RuntimeError("Cloudflare keys missing")
    url = (
        "https://api.cloudflare.com/client/v4/accounts/" + account_id
        + "/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )
    last_error = None
    for attempt in range(CLOUDFLARE_TRIES):
        try:
            # prompt ki limit 2048 characters; steps 4 = tez aur kaafi achha
            response = requests.post(
                url,
                headers={"Authorization": "Bearer " + token},
                json={"prompt": prompt[:2000], "steps": 4},
                timeout=90,
            )
            response.raise_for_status()
            # Jawab: {"result": {"image": "<base64 text>"}, "success": true}
            image_text = response.json()["result"]["image"]
            return base64.b64decode(image_text)
        except Exception as err:
            last_error = err
            # Aakhri koshish ke baad intezaar nahi; warna 2, 4 second ruko
            if attempt < CLOUDFLARE_TRIES - 1:
                time.sleep(2 * (attempt + 1))
    raise last_error


def pollinations_image(prompt):
    # Opt-in fallback: watermark aur kam quality ho sakti hai
    url = "https://image.pollinations.ai/prompt/" + quote(prompt[:800])
    response = requests.get(
        url,
        params={"model": "flux", "width": 1024, "height": 768, "nologo": "true"},
        timeout=120,
    )
    response.raise_for_status()
    if "image" not in response.headers.get("content-type", ""):
        raise RuntimeError("response image nahi hai")
    return response.content


# Default: sirf Cloudflare. Pollinations tab jab .env mein IMAGE_FALLBACK=pollinations ho
PROVIDERS = [("cloudflare", cloudflare_image)]
if os.getenv("IMAGE_FALLBACK", "").lower() == "pollinations":
    PROVIDERS.append(("pollinations", pollinations_image))


def generate_image(prompt):
    # (image_bytes, provider_naam) deta hai; sab fail hon to RuntimeError
    errors = []
    for name, func in PROVIDERS:
        try:
            return func(prompt), name
        except Exception as err:
            errors.append(name + ": " + short_error(err))
    raise RuntimeError(" | ".join(errors))
