# schemas.py - structured data ki shapes (Pydantic models)
from typing import Literal, Optional

from pydantic import BaseModel, Field


class RouterDecision(BaseModel):
    """Router ka faisla: research chahiye ya nahi."""

    # closed_book = apne ilm se likho, hybrid = thodi research, open_book = poori research
    mode: Literal["closed_book", "hybrid", "open_book"]
    # Faisle ki wajah (debug aur UI ke liye)
    reason: str
    # Search queries (closed_book mein khali rehti hain)
    queries: list[str] = Field(default_factory=list)
    # Kitne purane din tak ki sources chalengi (None = koi limit nahi)
    recency_days: Optional[int] = None


class EvidenceItem(BaseModel):
    """Research se mila ek source."""

    title: str
    url: str
    # ISO date jaise "2026-12-10"; kai sources mein date nahi hoti
    published_at: Optional[str] = None
    snippet: str = ""
    source: Optional[str] = None


class Task(BaseModel):
    """Blog ka ek section (ek worker ka kaam)."""

    id: int
    title: str
    # Is section ke baad reader kya samjhega
    goal: str
    bullets: list[str] = Field(default_factory=list)
    target_words: int = 250
    needs_code: bool = False
    needs_citations: bool = False


class Plan(BaseModel):
    """Poore blog ka outline."""

    blog_title: str
    audience: str
    tone: str
    tasks: list[Task]


class ImageSpec(BaseModel):
    """Ek image ki tafseel."""

    # Markdown mein ye text image ki jagah rakha jata hai, jaise [[IMAGE_1]]
    placeholder: str
    filename: str
    alt: str
    caption: str
    prompt: str


class GlobalImagePlan(BaseModel):
    """Markdown (placeholders ke saath) aur images ki list."""

    md_with_placeholders: str
    images: list[ImageSpec] = Field(default_factory=list)


class ImageIdea(BaseModel):
    """LLM ka image idea (placeholder aur filename code khud lagata hai)."""

    # Kis '## ' heading ke foran baad image aaye (heading ka text)
    after_heading: str
    alt: str
    caption: str
    # AI image tool ke liye English prompt
    prompt: str


class ImageIdeas(BaseModel):
    images: list[ImageIdea] = Field(default_factory=list)
