# test_schemas.py - schemas aur state ke basic tests
import operator
from typing import get_type_hints

import pytest
from pydantic import ValidationError

from blog_agent.schemas import GlobalImagePlan, ImageSpec, Plan, RouterDecision, Task
from blog_agent.state import State


def test_router_decision_valid():
    decision = RouterDecision(mode="hybrid", reason="naya topic", queries=["langgraph"], recency_days=30)
    assert decision.mode == "hybrid"
    assert len(decision.queries) == 1


def test_router_decision_rejects_bad_mode():
    # galat mode par ValidationError aana chahiye
    with pytest.raises(ValidationError):
        RouterDecision(mode="random", reason="x")


def test_plan_defaults():
    task = Task(id=1, title="Intro", goal="Basics samjhana")
    plan = Plan(blog_title="Title", audience="beginners", tone="simple", tasks=[task])
    assert plan.tasks[0].target_words == 250
    assert plan.tasks[0].needs_code is False


def test_image_plan_holds_specs():
    spec = ImageSpec(placeholder="[[IMAGE_1]]", filename="a.png", alt="alt", caption="cap", prompt="draw")
    image_plan = GlobalImagePlan(md_with_placeholders="text [[IMAGE_1]]", images=[spec])
    assert image_plan.images[0].placeholder == "[[IMAGE_1]]"


def test_sections_uses_add_reducer():
    # State ke sections field par operator.add laga hona chahiye
    hints = get_type_hints(State, include_extras=True)
    assert hints["sections"].__metadata__[0] is operator.add
