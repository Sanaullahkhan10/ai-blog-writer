# state.py - graph ki shared state
import operator
from typing import Annotated, Optional, TypedDict

from blog_agent.schemas import EvidenceItem, ImageSpec, Plan


# total=False: har node sirf apne hisse ki keys likhta hai
class State(TypedDict, total=False):
    topic: str
    mode: str
    route_reason: str
    queries: list[str]
    recency_days: Optional[int]
    evidence: list[EvidenceItem]
    plan: Plan
    # Annotated + operator.add: parallel workers apni (id, text) entry JODTE hain,
    # purani entries overwrite nahi hoti
    sections: Annotated[list[tuple[int, str]], operator.add]
    merged_md: str
    md_with_placeholders: str
    image_specs: list[ImageSpec]
    images_dir: str
    image_log: list[str]
    final_md: str
