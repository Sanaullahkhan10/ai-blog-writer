# test_citations.py - citation helpers ke tests
from blog_agent.citations import build_references, find_cited, format_evidence, strip_invalid
from blog_agent.schemas import EvidenceItem


def make_evidence():
    first = EvidenceItem(title="First [A]", url="https://a.com", published_at="2026-12-01", source="a.com", snippet="s1")
    second = EvidenceItem(title="Second", url="https://b.com", source="b.com", snippet="s2")
    return [first, second]


def test_format_evidence_numbers_sources():
    text = format_evidence(make_evidence())
    assert text.startswith("[1] First")
    assert "[2] Second" in text
    assert "date unknown" in text


def test_find_cited_ignores_code_blocks():
    text = "Fact [2].\n```python\nvalue = items[1]\n```\n"
    assert find_cited(text, 2) == [2]


def test_strip_invalid_keeps_code():
    text = "Good [1] bad [5].\n```python\nx[5]\n```\n"
    cleaned = strip_invalid(text, 2)
    assert "[1]" in cleaned
    assert cleaned.count("[5]") == 1
    assert "x[5]" in cleaned


def test_references_only_cited():
    refs = build_references("Claim [2].", make_evidence())
    assert "https://b.com" in refs
    assert "https://a.com" not in refs


def test_references_empty_when_nothing_cited():
    assert build_references("No citations here.", make_evidence()) == ""
    assert build_references("Claim [1].", []) == ""
