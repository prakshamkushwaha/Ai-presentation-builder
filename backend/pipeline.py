"""
Orchestrates the full generation pipeline:

    prompt -> outline -> per-slide content -> charts -> images -> PPT -> PDF

Chart and image assets are rendered once and reused by both exporters,
rather than each exporter regenerating them independently.
"""

import os

import ai
from chart_generator import generate_chart_image
from image_generator import generate_image
from ppt_generator import build_pptx
from pdf_generator import build_pdf


def _strip_internal_fields(slide: dict) -> dict:
    return {k: v for k, v in slide.items() if not k.startswith("_")}


def generate_presentation(topic: str, tone: str, num_slides: int, output_dir: str) -> dict:
    """Run the full pipeline. Returns {deck, pptx_path, pdf_path}."""
    os.makedirs(output_dir, exist_ok=True)

    # 1. AI generates outline
    outline = ai.generate_outline(topic, tone, num_slides)

    # 2. Generate slide content, one slide at a time, using the outline as context
    slides = []
    for i in range(len(outline)):
        content = ai.generate_slide_content(topic, tone, outline, i)
        slides.append(content)

    # 3. Generate charts (for any chart-layout slides)
    for slide in slides:
        if slide.get("layout") == "chart":
            slide["_chartImagePath"] = generate_chart_image(slide, output_dir)

    # 4. Generate images (for any image-layout slides)
    for slide in slides:
        if slide.get("layout") == "image":
            prompt = slide.get("imagePrompt") or slide.get("title") or topic
            slide["_imagePath"] = generate_image(prompt, output_dir)

    deck_for_export = {"topic": topic, "tone": tone, "slides": slides}

    # 5. Build PPT (reuses the chart/image assets generated above)
    pptx_path = build_pptx(deck_for_export, output_dir)

    # 6. Build PDF (reuses the same assets)
    pdf_path = build_pdf(deck_for_export, output_dir)

    # 7. Deck returned to the client should not leak server-local file paths
    clean_deck = {
        "topic": topic,
        "tone": tone,
        "slides": [_strip_internal_fields(s) for s in slides],
    }

    return {"deck": clean_deck, "pptx_path": pptx_path, "pdf_path": pdf_path}
