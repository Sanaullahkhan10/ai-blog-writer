# test_research.py - helper functions ke tests
from datetime import date

from blog_agent.nodes.research import dedupe_urls, filter_recent, parse_date
from blog_agent.schemas import EvidenceItem


def make_item(url, published_at=None):
    return EvidenceItem(title="t", url=url, published_at=published_at)


def test_parse_date_formats():
    assert parse_date("2026-12-01") == date(2026, 12, 1)
    assert parse_date("Wed, 10 Dec 2026 10:00:00 GMT") == date(2026, 12, 10)
    assert parse_date("garbage") is None
    assert parse_date(None) is None


def test_dedupe_keeps_first():
    items = [make_item("https://a.com/x/"), make_item("https://A.com/x"), make_item("https://b.com")]
    assert len(dedupe_urls(items)) == 2


def test_filter_recent_window():
    today = date(2026, 12, 10)
    items = [make_item("https://a.com", "2026-12-01"), make_item("https://b.com", "2026-10-01")]
    kept = filter_recent(items, 30, today, True)
    assert len(kept) == 1
    assert kept[0].url == "https://a.com"


def test_filter_undated_rule():
    today = date(2026, 12, 10)
    items = [make_item("https://a.com")]
    assert len(filter_recent(items, 30, today, True)) == 1
    assert len(filter_recent(items, 30, today, False)) == 0


def test_no_recency_keeps_all():
    items = [make_item("https://a.com", "2020-01-01")]
    assert len(filter_recent(items, None, date(2026, 12, 10), False)) == 1
