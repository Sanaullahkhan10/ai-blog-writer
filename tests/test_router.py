# test_router.py - routing ka faisla (LLM ke baghair)
from blog_agent.graph import route_after_router


def test_closed_book_skips_research():
    assert route_after_router({"mode": "closed_book"}) == "orchestrator"


def test_other_modes_go_to_research():
    assert route_after_router({"mode": "hybrid"}) == "research"
    assert route_after_router({"mode": "open_book"}) == "research"


def test_missing_mode_goes_to_research():
    assert route_after_router({}) == "research"
