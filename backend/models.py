"""
Data shapes shared across the backend.

Kept as plain dicts at the boundary (JSON in, JSON out) with light
validation helpers rather than a heavy ORM/schema library, since the
"database" here is just the deck JSON moving between the AI, the
editor, and the exporters.
"""

from dataclasses import dataclass, field
from typing import List, Optional


VALID_LAYOUTS = {"title", "bullets", "twoColumn", "quote", "section", "chart", "image", "closing"}


@dataclass
class Slide:
    layout: str
    title: str = ""
    subtitle: str = ""
    bullets: List[str] = field(default_factory=list)
    leftHeading: str = ""
    leftBullets: List[str] = field(default_factory=list)
    rightHeading: str = ""
    rightBullets: List[str] = field(default_factory=list)
    quote: str = ""
    attribution: str = ""
    # chart layout
    chartType: str = "bar"  # bar | line | pie
    chartTitle: str = ""
    categories: List[str] = field(default_factory=list)
    seriesName: str = ""
    seriesValues: List[float] = field(default_factory=list)
    # image layout
    imagePrompt: str = ""
    caption: str = ""

    @staticmethod
    def from_dict(d: dict) -> "Slide":
        valid_fields = Slide.__dataclass_fields__.keys()
        clean = {k: v for k, v in d.items() if k in valid_fields}
        if clean.get("layout") not in VALID_LAYOUTS:
            clean["layout"] = "bullets"
        return Slide(**clean)


@dataclass
class Deck:
    topic: str
    tone: str
    slides: List[Slide]

    @staticmethod
    def from_dict(d: dict) -> "Deck":
        slides = [Slide.from_dict(s) for s in d.get("slides", [])]
        return Deck(topic=d.get("topic", ""), tone=d.get("tone", ""), slides=slides)

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "tone": self.tone,
            "slides": [s.__dict__ for s in self.slides],
        }
