# research.py - Tavily se sources lata hai, duplicate aur purane sources hataata hai
import os
from datetime import date, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

from tavily import TavilyClient

from blog_agent.config import require_keys
from blog_agent.schemas import EvidenceItem
from blog_agent.sources import is_blocked
from blog_agent.state import State

# Ek query se kitne results maangne hain, aur aakhir mein kul kitne rakhne hain
RESULTS_PER_QUERY = 5
MAX_EVIDENCE = 8


def parse_date(text):
    # Date text ko date object banata hai; samajh na aaye to None
    if not text:
        return None
    # Pehle ISO format try karo: "2026-12-10..." (pehle 10 characters)
    try:
        return date.fromisoformat(str(text)[:10])
    except ValueError:
        pass
    # Phir news wala format try karo: "Wed, 10 Dec 2026 10:00:00 GMT"
    try:
        return parsedate_to_datetime(str(text)).date()
    except (TypeError, ValueError):
        return None


def dedupe_urls(items):
    # Same URL dobara aaye to pehla rakho, baaki hatao
    seen = []
    unique = []
    for item in items:
        key = item.url.strip().rstrip("/").lower()
        if key not in seen:
            seen.append(key)
            unique.append(item)
    return unique


def filter_recent(items, recency_days, today, keep_undated):
    # recency_days None ho to koi filter nahi
    if recency_days is None:
        return items
    cutoff = today - timedelta(days=recency_days)
    kept = []
    for item in items:
        published = parse_date(item.published_at)
        if published is None:
            # Date maloom nahi: sirf tab rakho jab keep_undated True ho
            if keep_undated:
                kept.append(item)
        elif published >= cutoff:
            kept.append(item)
    return kept


def search_one(client, query, mode, recency_days):
    options = {"query": query, "max_results": RESULTS_PER_QUERY, "search_depth": "basic"}
    # open_book: news search (isme published_date milti hai) aur days ki limit
    if mode == "open_book":
        options["topic"] = "news"
        if recency_days is not None:
            options["days"] = recency_days
    response = client.search(**options)

    items = []
    for result in response.get("results", []):
        url = result.get("url", "")
        if url == "" or is_blocked(url):
            continue
        published = parse_date(result.get("published_date"))
        published_text = None
        if published is not None:
            published_text = published.isoformat()
        item = EvidenceItem(
            title=result.get("title", "") or url,
            url=url,
            published_at=published_text,
            snippet=str(result.get("content", ""))[:400],
            source=urlparse(url).netloc,
        )
        items.append(item)
    return items


def research_node(state: State) -> dict:
    require_keys()
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    mode = state.get("mode", "hybrid")
    recency_days = state.get("recency_days")
    queries = state.get("queries", [])

    all_items = []
    for query in queries:
        try:
            all_items = all_items + search_one(client, query, mode, recency_days)
        except Exception as err:
            # Ek query fail ho to baaki chalti rahein
            print("   research warning:", type(err).__name__, str(err)[:100].replace("\n", " "))

    unique_items = dedupe_urls(all_items)
    # open_book mein bina date wale sources nahi rakhte
    keep_undated = mode != "open_book"
    recent_items = filter_recent(unique_items, recency_days, date.today(), keep_undated)
    return {"evidence": recent_items[:MAX_EVIDENCE]}
