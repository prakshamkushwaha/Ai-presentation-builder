import os

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

import ai
from models import Deck
from pipeline import generate_presentation
from ppt_generator import build_pptx
from pdf_generator import build_pdf

router = APIRouter()


def _output_dir() -> str:
    return os.environ.get("OUTPUT_DIR", "../outputs")


def _to_url(path: str) -> str:
    """Backend serves OUTPUT_DIR at /outputs (see app.py) — map a file path to its public URL."""
    return f"/outputs/{os.path.basename(path)}"


class GenerateRequest(BaseModel):
    topic: str
    tone: str = "Professional"
    numSlides: int = 6


class RegenerateSlideRequest(BaseModel):
    topic: str = ""
    tone: str = "Professional"
    slides: List[Dict[str, Any]]
    index: int


class ExportRequest(BaseModel):
    topic: str = ""
    tone: str = ""
    slides: List[Dict[str, Any]]


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/generate")
def generate(body: GenerateRequest):
    """
    Full pipeline in one call, matching the app's workflow:
    prompt -> outline -> slide content -> charts -> images -> PPT -> PDF -> links.
    """
    topic = body.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="topic is required")
    num_slides = max(3, min(body.numSlides, 12))

    try:
        result = generate_presentation(topic, body.tone, num_slides, _output_dir())
    except ai.AIError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {e}")

    return {
        "deck": result["deck"],
        "pptxUrl": _to_url(result["pptx_path"]),
        "pdfUrl": _to_url(result["pdf_path"]),
    }


@router.post("/regenerate-slide")
def regenerate_slide(body: RegenerateSlideRequest):
    try:
        updated = ai.regenerate_slide(body.topic, body.tone, body.slides, body.index)
    except ai.AIError as e:
        raise HTTPException(status_code=502, detail=str(e))
    return updated


@router.post("/export/pptx")
def export_pptx(body: ExportRequest):
    try:
        deck = Deck.from_dict(body.model_dump()).to_dict()
        path = build_pptx(deck, _output_dir())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {e}")
    return {"pptxUrl": _to_url(path)}


@router.post("/export/pdf")
def export_pdf(body: ExportRequest):
    try:
        deck = Deck.from_dict(body.model_dump()).to_dict()
        path = build_pdf(deck, _output_dir())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {e}")
    return {"pdfUrl": _to_url(path)}
