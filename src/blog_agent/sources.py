# sources.py - kam-maiyaar (social/video) sites ko research se bahar rakhta hai
from urllib.parse import urlparse

BLOCKED_DOMAINS = [
    "instagram.com",
    "youtube.com",
    "youtu.be",
    "facebook.com",
    "tiktok.com",
    "pinterest.com",
    "x.com",
    "twitter.com",
]


def is_blocked(url):
    # URL se sirf host nikalo, jaise "www.instagram.com"
    host = urlparse(url).netloc.lower().split(":")[0]
    for domain in BLOCKED_DOMAINS:
        # exact match ya subdomain (www., m.); "box.com" aur "x.com" mein confuse nahi hona
        if host == domain or host.endswith("." + domain):
            return True
    return False
