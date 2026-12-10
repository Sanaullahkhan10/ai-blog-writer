# test_pipeline_and_inline.py - merge_update aur inline-code citation safety
from blog_agent.citations import find_cited, strip_invalid
from blog_agent.pipeline import merge_update


def test_merge_update_adds_sections():
    state = {"topic": "x", "sections": []}
    merge_update(state, {"sections": [(2, "b")]})
    merge_update(state, {"sections": [(1, "a")]})
    assert state["sections"] == [(2, "b"), (1, "a")]


def test_merge_update_overwrites_other_keys():
    state = {"mode": "hybrid"}
    merge_update(state, {"mode": "open_book"})
    assert state["mode"] == "open_book"


def test_inline_code_is_not_stripped():
    text = "Use `fruits[1]` to read. Fake claim [7]."
    cleaned = strip_invalid(text, 0)
    assert "`fruits[1]`" in cleaned
    assert "[7]" not in cleaned


def test_inline_code_is_not_a_citation():
    assert find_cited("Index with `fruits[1]` only.", 3) == []
    assert find_cited("Real claim [1] and `x[2]`.", 3) == [1]
