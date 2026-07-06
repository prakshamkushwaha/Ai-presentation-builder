"""
Builds a PDF from deck JSON, one landscape page per slide.

Mirrors ppt_generator.py's layouts and Prisma-style palette (black
background, cream text, Instrument Serif italic accents) so the PDF and
PPTX exports of the same deck look the same.
"""

import os
import uuid

from reportlab.lib.pagesizes import landscape
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

from chart_generator import generate_chart_image
from image_generator import generate_image

PAGE_SIZE = landscape((13.333 * inch, 7.5 * inch))
PAGE_W, PAGE_H = PAGE_SIZE
MARGIN = 0.7 * inch

BLACK = HexColor("#000000")
CREAM = HexColor("#FAFAFA")
MUTED = HexColor("#8A8A83")
LINE = HexColor("#3A3A3A")
GHOST = HexColor("#212121")

# reportlab ships with a fixed base-14 font set (no Almarai / Instrument Serif
# available without embedding), so headings/body use Helvetica and italic
# accents use Helvetica-Oblique as the closest built-in stand-in.
HEAD_FONT = "Helvetica-Bold"
BODY_FONT = "Helvetica"
LABEL_FONT = "Helvetica"
SERIF_ITALIC_FONT = "Helvetica-Oblique"


def _y(top_from_top_inches):
    """reportlab's origin is bottom-left; convert a top-origin inch offset."""
    return PAGE_H - (top_from_top_inches * inch)


def _text(c, x_in, top_in, text, font, size, color, align="left"):
    c.setFont(font, size)
    c.setFillColor(color)
    x = x_in * inch
    y = _y(top_in)
    if align == "center":
        c.drawCentredString(x, y, text)
    elif align == "right":
        c.drawRightString(x, y, text)
    else:
        c.drawString(x, y, text)


def _wrapped_text(c, x_in, top_in, max_width_in, text, font, size, color, leading=1.35):
    from reportlab.pdfbase.pdfmetrics import stringWidth

    words = text.split()
    lines, current = [], ""
    max_width_pt = max_width_in * inch
    for word in words:
        trial = (current + " " + word).strip()
        if stringWidth(trial, font, size) <= max_width_pt:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)

    c.setFont(font, size)
    c.setFillColor(color)
    y = _y(top_in)
    for line in lines:
        c.drawString(x_in * inch, y, line)
        y -= size * leading
    return lines


def _new_page(c):
    c.setFillColor(BLACK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)


def _eyebrow(c, text):
    _text(c, MARGIN / inch, 0.65, text, LABEL_FONT, 11, MUTED)


def _page_title_slide(c, s, index, total):
    _new_page(c)
    _eyebrow(c, "PRESENTATION")
    _wrapped_text(c, MARGIN / inch, 3.0, 11.9, s.get("title", ""), HEAD_FONT, 34, CREAM)
    if s.get("subtitle"):
        _text(c, MARGIN / inch, 4.3, s["subtitle"], SERIF_ITALIC_FONT, 15, MUTED)
    _text(c, MARGIN / inch, 7.0, f"{index + 1:02d} / {total:02d}", LABEL_FONT, 10, MUTED)


def _page_section_slide(c, s, index, total):
    _new_page(c)
    c.setFont(LABEL_FONT, 90)
    c.setFillColor(GHOST)
    c.drawRightString(PAGE_W - 0.6 * inch, PAGE_H - 2.2 * inch, f"{index + 1:02d}")
    _wrapped_text(c, MARGIN / inch, 3.2, 8, s.get("title", ""), HEAD_FONT, 30, CREAM)
    c.setFillColor(CREAM)
    c.rect(MARGIN, PAGE_H - 4.3 * inch, 1.3 * inch, 3, fill=1, stroke=0)


def _page_bullets_slide(c, s, index, total):
    _new_page(c)
    _eyebrow(c, f"{index + 1:02d}")
    _wrapped_text(c, MARGIN / inch, 1.3, 11.9, s.get("title", ""), HEAD_FONT, 26, CREAM)
    y_top = 2.35
    for i, bullet in enumerate(s.get("bullets") or []):
        c.setFont(LABEL_FONT, 11)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, _y(y_top), f"{i + 1:02d}")
        _wrapped_text(c, (MARGIN / inch) + 0.5, y_top, 11.2, bullet, BODY_FONT, 16, CREAM)
        y_top += 0.6


def _page_two_column_slide(c, s, index, total):
    _new_page(c)
    _eyebrow(c, f"{index + 1:02d}")
    _wrapped_text(c, MARGIN / inch, 1.3, 11.9, s.get("title", ""), HEAD_FONT, 26, CREAM)

    col_w = (13.333 - 2 * (MARGIN / inch) - 0.6) / 2
    left_x = MARGIN / inch
    right_x = left_x + col_w + 0.6
    divider_x = (right_x - 0.3) * inch
    c.setStrokeColor(LINE)
    c.line(divider_x, _y(2.2), divider_x, _y(6.6))

    for x, heading_key, bullets_key in [
        (left_x, "leftHeading", "leftBullets"),
        (right_x, "rightHeading", "rightBullets"),
    ]:
        _text(c, x, 2.3, (s.get(heading_key) or "").upper(), LABEL_FONT, 10, MUTED)
        y_top = 2.75
        for bullet in s.get(bullets_key) or []:
            _wrapped_text(c, x, y_top, col_w - 0.2, bullet, BODY_FONT, 13, CREAM)
            y_top += 0.5


def _page_quote_slide(c, s, index, total):
    _new_page(c)
    quote_text = f'"{s.get("quote", "")}"'
    _wrapped_text(c, 1.5, 3.0, 10.3, quote_text, SERIF_ITALIC_FONT, 22, CREAM)
    c.setFillColor(CREAM)
    c.rect(PAGE_W / 2 - 0.3 * inch, PAGE_H - 4.6 * inch, 0.6 * inch, 3, fill=1, stroke=0)
    _text(c, 13.333 / 2, 4.85, f'— {s.get("attribution", "")}', LABEL_FONT, 12, MUTED, align="center")


def _page_chart_slide(c, s, index, total, tmp_dir):
    _new_page(c)
    _eyebrow(c, f"{index + 1:02d}")
    _wrapped_text(c, MARGIN / inch, 1.3, 11.9, s.get("title", ""), HEAD_FONT, 26, CREAM)
    img_path = s.get("_chartImagePath") or generate_chart_image(s, tmp_dir)
    c.drawImage(
        img_path,
        MARGIN,
        PAGE_H - 6.5 * inch,
        width=13.333 * inch - 2 * MARGIN,
        height=4.5 * inch,
        preserveAspectRatio=True,
        mask="auto",
    )


def _page_image_slide(c, s, index, total, tmp_dir):
    _new_page(c)
    _eyebrow(c, f"{index + 1:02d}")
    _wrapped_text(c, MARGIN / inch, 1.3, 11.9, s.get("title", ""), HEAD_FONT, 26, CREAM)
    img_path = s.get("_imagePath") or generate_image(s.get("imagePrompt", s.get("title", "")), tmp_dir)
    c.drawImage(
        img_path,
        MARGIN,
        PAGE_H - 6.1 * inch,
        width=6 * inch,
        height=4.1 * inch,
        preserveAspectRatio=True,
        mask="auto",
    )
    if s.get("caption"):
        _text(c, MARGIN / inch, 6.3, s["caption"], LABEL_FONT, 10, MUTED)


def _page_closing_slide(c, s, index, total):
    _new_page(c)
    _eyebrow(c, "THANK YOU")
    _wrapped_text(c, MARGIN / inch, 2.9, 11.9, s.get("title", ""), HEAD_FONT, 32, CREAM)
    y_top = 4.0
    for i, bullet in enumerate(s.get("bullets") or []):
        c.setFont(LABEL_FONT, 10)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, _y(y_top), f"{i + 1:02d}")
        _wrapped_text(c, (MARGIN / inch) + 0.5, y_top, 11.2, bullet, BODY_FONT, 14, CREAM)
        y_top += 0.5
    _text(c, MARGIN / inch, 7.0, "DRAFT — END", LABEL_FONT, 10, MUTED)


PAGE_BUILDERS = {
    "title": lambda c, s, i, t, tmp: _page_title_slide(c, s, i, t),
    "section": lambda c, s, i, t, tmp: _page_section_slide(c, s, i, t),
    "bullets": lambda c, s, i, t, tmp: _page_bullets_slide(c, s, i, t),
    "twoColumn": lambda c, s, i, t, tmp: _page_two_column_slide(c, s, i, t),
    "quote": lambda c, s, i, t, tmp: _page_quote_slide(c, s, i, t),
    "chart": lambda c, s, i, t, tmp: _page_chart_slide(c, s, i, t, tmp),
    "image": lambda c, s, i, t, tmp: _page_image_slide(c, s, i, t, tmp),
    "closing": lambda c, s, i, t, tmp: _page_closing_slide(c, s, i, t),
}


def build_pdf(deck: dict, output_dir: str) -> str:
    """Build a PDF from deck JSON, return the saved file path."""
    os.makedirs(output_dir, exist_ok=True)

    filename = f"deck_{uuid.uuid4().hex[:10]}.pdf"
    path = os.path.join(output_dir, filename)
    c = canvas.Canvas(path, pagesize=PAGE_SIZE)

    slides = deck.get("slides", [])
    total = len(slides)
    for i, slide_data in enumerate(slides):
        layout = slide_data.get("layout", "bullets")
        builder = PAGE_BUILDERS.get(layout, PAGE_BUILDERS["bullets"])
        builder(c, slide_data, i, total, output_dir)
        c.showPage()

    c.save()
    return path
