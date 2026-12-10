# test_sources.py - blocklist ke tests
from blog_agent.sources import is_blocked


def test_blocked_social_sites():
    assert is_blocked("https://www.instagram.com/p/abc") is True
    assert is_blocked("https://youtu.be/xyz") is True
    assert is_blocked("https://m.youtube.com/watch?v=1") is True


def test_allowed_sites():
    assert is_blocked("https://docs.langchain.com/x") is False
    # box.com ko x.com samajh kar block nahi karna
    assert is_blocked("https://box.com/a") is False
