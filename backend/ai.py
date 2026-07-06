"""
Wraps calls to the Anthropic API for content generation.

The AI's only job is to write structured JSON content. It never makes
design decisions — layout rendering, colors, and fonts all live in
ppt_generator.py / pdf_generator.py / the frontend's SlideCanvas.
"""

import json
import os
import re

import requests

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"


class AIError(Exception):
    pass


def _api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise AIError(
            "ANTHROPIC_API_KEY is not set. Copy backend/.env.example to backend/.env "
            "and add your key."
        )
    return key


def _model() -> str:
    return os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")


def _strip_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    return text


def _call_claude(system_prompt: str, user_prompt: str, max_tokens: int = 1400) -> dict:
    headers = {
        "x-api-key": _api_key(),
        "anthropic-version": ANTHROPIC_VERSION,
        "content-type": "application/json",
    }
    payload = {
        "model": _model(),
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }
    resp = requests.post(ANTHROPIC_API_URL, headers=headers, json=payload, timeout=60)
    if resp.status_code != 200:
        raise AIError(f"Anthropic API error {resp.status_code}: {resp.text[:300]}")

    data = resp.json()
    text = "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    )
    cleaned = _strip_fences(text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise AIError(f"Model did not return valid JSON: {e}. Raw: {cleaned[:300]}")


DECK_SYSTEM_PROMPT = """You are a presentation content writer.
Return ONLY a raw JSON object — no markdown fences, no preamble, no commentary.

Schema:
{
  "slides": [
    {
      "layout": "title" | "bullets" | "twoColumn" | "quote" | "section" | "chart" | "image" | "closing",
      "title": "string",
      "subtitle": "string, optional",
      "bullets": ["string", ...]   (max 4, under 10 words each, for 'bullets'/'closing')
      "leftHeading": "string", "leftBullets": ["string", ...] (twoColumn only, max 3)
      "rightHeading": "string", "rightBullets": ["string", ...] (twoColumn only, max 3)
      "quote": "string", "attribution": "string"   (quote layout only)
      "chartType": "bar" | "line" | "pie",
      "chartTitle": "string",
      "categories": ["string", ...],
      "seriesName": "string",
      "seriesValues": [number, ...]   (chart layout only — categories and seriesValues must be same length, use plausible illustrative numbers if no real data was given)
      "imagePrompt": "string describing the image in a few words",
      "caption": "string"   (image layout only)
    }
  ]
}

Rules:
- The FIRST slide must have layout "title".
- The LAST slide must have layout "closing" (title + 1-3 short next-step bullets).
- Vary the middle layouts — do not repeat "bullets" for every slide. Use a chart only if the topic
  plausibly involves data/metrics/trends; use image only when a visual would clearly help.
- Keep all text tight and concrete, no filler phrases.
- The number of slides must exactly match what is requested."""

SLIDE_SYSTEM_PROMPT = """You are a presentation content writer regenerating a single slide.
Return ONLY a raw JSON object for one slide (same field schema as the deck generator, only the
fields relevant to its layout) — no markdown fences, no preamble. Keep it consistent in tone with
the rest of the deck and keep text tight and concrete."""


OUTLINE_SYSTEM_PROMPT = """You are a presentation outline writer.
Return ONLY a raw JSON object — no markdown fences, no preamble.

Schema:
{ "outline": [ { "layout": "title" | "bullets" | "twoColumn" | "quote" | "section" | "chart" | "image" | "closing", "title": "string (working title for the slide)" }, ... ] }

Rules:
- The FIRST entry must have layout "title". The LAST entry must have layout "closing".
- Vary the middle layouts — do not repeat "bullets" for every slide. Use "chart" only if the topic
  plausibly involves data/metrics/trends, and "image" only when a visual clearly helps.
- The number of entries must exactly match what is requested.
- Titles should be short and concrete — this is a skeleton, not the final copy."""

SLIDE_CONTENT_SYSTEM_PROMPT = """You are a presentation content writer filling in one slide of an
already-planned deck. Return ONLY a raw JSON object for this single slide — no markdown fences, no
preamble. You are given the slide's layout and working title; keep that layout, and you may refine
the title slightly if it makes it stronger. Fill in only the fields relevant to that layout, using
the same schema as the deck generator:

title, subtitle (title layout);
bullets (max 4, under 10 words each — for bullets/closing layouts);
leftHeading, leftBullets, rightHeading, rightBullets (twoColumn, max 3 bullets each side);
quote, attribution (quote layout);
chartType ("bar"|"line"|"pie"), chartTitle, categories, seriesName, seriesValues
  (chart layout — categories and seriesValues arrays must be the same length; use plausible
  illustrative numbers if no real data exists);
imagePrompt (a few words describing the image), caption (image layout).

Keep text tight, concrete, and consistent in tone with the rest of the deck."""


def generate_outline(topic: str, tone: str, num_slides: int) -> list:
    user_prompt = f"Topic: {topic}\nTone: {tone}\nNumber of slides: {num_slides}"
    result = _call_claude(OUTLINE_SYSTEM_PROMPT, user_prompt, max_tokens=600)
    outline = result.get("outline")
    if not isinstance(outline, list) or not outline:
        raise AIError("Model response did not contain a non-empty 'outline' array.")
    return outline


def generate_slide_content(topic: str, tone: str, outline: list, index: int) -> dict:
    if index < 0 or index >= len(outline):
        raise AIError("Outline index out of range.")
    item = outline[index]
    outline_text = "\n".join(f"{i + 1}. ({o.get('layout')}) {o.get('title', '')}" for i, o in enumerate(outline))
    user_prompt = (
        f"Deck topic: {topic}\nTone: {tone}\nFull deck outline for context:\n{outline_text}\n\n"
        f"Now write the full content for slide {index + 1}: layout \"{item.get('layout')}\", "
        f"working title \"{item.get('title')}\"."
    )
    result = _call_claude(SLIDE_CONTENT_SYSTEM_PROMPT, user_prompt, max_tokens=500)
    result["layout"] = item.get("layout", "bullets")
    result.setdefault("title", item.get("title", ""))
    return result


def generate_deck(topic: str, tone: str, num_slides: int) -> dict:
    user_prompt = f"Topic: {topic}\nTone: {tone}\nNumber of slides: {num_slides}"
    result = _call_claude(DECK_SYSTEM_PROMPT, user_prompt)
    if not isinstance(result.get("slides"), list) or not result["slides"]:
        raise AIError("Model response did not contain a non-empty 'slides' array.")
    return result


def regenerate_slide(topic: str, tone: str, slides: list, index: int) -> dict:
    if index < 0 or index >= len(slides):
        raise AIError("Slide index out of range.")
    outline = "\n".join(
        f"{i + 1}. ({s.get('layout')}) {s.get('title', '')}" for i, s in enumerate(slides)
    )
    current_layout = slides[index].get("layout", "bullets")
    user_prompt = (
        f"Deck topic: {topic}\nTone: {tone}\nFull outline for context:\n{outline}\n\n"
        f"Regenerate slide {index + 1}, which currently has layout \"{current_layout}\". "
        f"Keep the same layout."
    )
    result = _call_claude(SLIDE_SYSTEM_PROMPT, user_prompt, max_tokens=500)
    result["layout"] = current_layout
    return result
