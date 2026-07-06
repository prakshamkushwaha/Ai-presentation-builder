"""
Builds a .pptx file from deck JSON.

Every slide is built on the blank layout with manually placed shapes/
textboxes rather than relying on placeholder inheritance — this gives
predictable positioning regardless of the base template's own layouts.

Visual identity matches the "Prisma" template: black slide backgrounds,
warm cream text, Instrument Serif italic for accent/quote moments, and
Almarai for everything else. Fonts stick to what's specified even though
they may not be installed on every machine — PowerPoint substitutes
gracefully if so, same as the browser falls back to a system sans-serif.
"""

import os
import uuid

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

from chart_generator import generate_chart_image
from image_generator import generate_image

BLACK = RGBColor(0x00, 0x00, 0x00)
CREAM = RGBColor(0xFA, 0xFA, 0xFA)
MUTED = RGBColor(0x8A, 0x8A, 0x83)
LINE = RGBColor(0x3A, 0x3A, 0x3A)
GHOST = RGBColor(0x21, 0x21, 0x21)

HEAD_FONT = "Almarai"
BODY_FONT = "Almarai"
LABEL_FONT = "Almarai"
SERIF_ITALIC_FONT = "Instrument Serif"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN = Inches(0.7)


def _blank_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BLACK
    return slide


def _textbox(slide, left, top, width, height):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tb.text_frame.word_wrap = True
    return tb


def _set_run(paragraph, text, font, size, color, bold=False, italic=False):
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    return run


def _single_para(tb, text, font, size, color, bold=False, italic=False, align=PP_ALIGN.LEFT):
    tf = tb.text_frame
    tf.paragraphs[0].alignment = align
    _set_run(tf.paragraphs[0], text, font, size, color, bold, italic)
    return tf


def _eyebrow(slide, text):
    tb = _textbox(slide, MARGIN, Inches(0.5), Inches(4), Inches(0.4))
    _single_para(tb, text, LABEL_FONT, 11, MUTED, bold=True)


def _add_title_slide(prs, slide_data, index, total):
    slide = _blank_slide(prs)
    _eyebrow(slide, "PRESENTATION")

    tb = _textbox(slide, MARGIN, Inches(2.6), SLIDE_W - 2 * MARGIN, Inches(1.6))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 40, CREAM, bold=True)

    if slide_data.get("subtitle"):
        tb2 = _textbox(slide, MARGIN, Inches(4.1), SLIDE_W - 2 * MARGIN, Inches(0.8))
        _single_para(tb2, slide_data["subtitle"], SERIF_ITALIC_FONT, 18, MUTED, italic=True)

    footer = _textbox(slide, MARGIN, SLIDE_H - Inches(0.7), Inches(3), Inches(0.4))
    _single_para(footer, f"{index + 1:02d} / {total:02d}", LABEL_FONT, 11, MUTED)


def _add_section_slide(prs, slide_data, index, total):
    slide = _blank_slide(prs)

    ghost = _textbox(slide, SLIDE_W - Inches(4.5), Inches(0.2), Inches(4), Inches(2.5))
    _single_para(ghost, f"{index + 1:02d}", LABEL_FONT, 100, GHOST, bold=True, align=PP_ALIGN.RIGHT)

    tb = _textbox(slide, MARGIN, Inches(3.0), SLIDE_W - 2 * MARGIN, Inches(1.3))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 34, CREAM, bold=True)

    rule = slide.shapes.add_shape(1, MARGIN, Inches(4.1), Inches(1.4), Pt(4))
    rule.fill.solid()
    rule.fill.fore_color.rgb = CREAM
    rule.line.fill.background()


def _add_bullets_slide(prs, slide_data, index, total):
    slide = _blank_slide(prs)
    _eyebrow(slide, f"{index + 1:02d}")

    tb = _textbox(slide, MARGIN, Inches(0.95), SLIDE_W - 2 * MARGIN, Inches(0.9))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 30, CREAM, bold=True)

    body = _textbox(slide, MARGIN, Inches(2.1), SLIDE_W - 2 * MARGIN, Inches(4.6))
    tf = body.text_frame
    tf.word_wrap = True
    bullets = slide_data.get("bullets") or []
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        _set_run(p, f"{i + 1:02d}   ", LABEL_FONT, 13, MUTED, bold=True)
        _set_run(p, bullet, BODY_FONT, 18, CREAM)


def _add_two_column_slide(prs, slide_data, index, total):
    slide = _blank_slide(prs)
    _eyebrow(slide, f"{index + 1:02d}")

    tb = _textbox(slide, MARGIN, Inches(0.95), SLIDE_W - 2 * MARGIN, Inches(0.9))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 30, CREAM, bold=True)

    col_w = (SLIDE_W - 2 * MARGIN - Inches(0.6)) / 2
    left_x = MARGIN
    right_x = MARGIN + col_w + Inches(0.6)
    col_top = Inches(2.1)

    divider = slide.shapes.add_connector(1, right_x - Inches(0.3), col_top, right_x - Inches(0.3), Inches(6.6))
    divider.line.color.rgb = LINE
    divider.line.width = Pt(1)

    for x, heading_key, bullets_key in [
        (left_x, "leftHeading", "leftBullets"),
        (right_x, "rightHeading", "rightBullets"),
    ]:
        heading_tb = _textbox(slide, x, col_top, col_w, Inches(0.5))
        _single_para(heading_tb, (slide_data.get(heading_key) or "").upper(), LABEL_FONT, 12, MUTED, bold=True)

        body = _textbox(slide, x, col_top + Inches(0.55), col_w, Inches(4))
        tf = body.text_frame
        tf.word_wrap = True
        bullets = slide_data.get(bullets_key) or []
        for i, bullet in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(10)
            _set_run(p, bullet, BODY_FONT, 15, CREAM)


def _add_quote_slide(prs, slide_data, index, total):
    slide = _blank_slide(prs)

    tb = _textbox(slide, Inches(1.5), Inches(2.5), SLIDE_W - Inches(3), Inches(2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _set_run(p, f'"{slide_data.get("quote", "")}"', SERIF_ITALIC_FONT, 28, CREAM, italic=True)

    rule = slide.shapes.add_shape(1, SLIDE_W / 2 - Inches(0.3), Inches(4.6), Inches(0.6), Pt(3))
    rule.fill.solid()
    rule.fill.fore_color.rgb = CREAM
    rule.line.fill.background()

    attr = _textbox(slide, Inches(1.5), Inches(4.85), SLIDE_W - Inches(3), Inches(0.5))
    _single_para(attr, f'— {slide_data.get("attribution", "")}', LABEL_FONT, 13, MUTED, align=PP_ALIGN.CENTER)


def _add_chart_slide(prs, slide_data, index, total, tmp_dir):
    slide = _blank_slide(prs)
    _eyebrow(slide, f"{index + 1:02d}")

    tb = _textbox(slide, MARGIN, Inches(0.95), SLIDE_W - 2 * MARGIN, Inches(0.9))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 30, CREAM, bold=True)

    chart_type = (slide_data.get("chartType") or "bar").lower()
    categories = slide_data.get("categories") or []
    values = slide_data.get("seriesValues") or []

    if categories and values and len(categories) == len(values):
        chart_data = CategoryChartData()
        chart_data.categories = categories
        chart_data.add_series(slide_data.get("seriesName") or "Series", values)

        xl_type = {
            "bar": XL_CHART_TYPE.COLUMN_CLUSTERED,
            "line": XL_CHART_TYPE.LINE_MARKERS,
            "pie": XL_CHART_TYPE.PIE,
        }.get(chart_type, XL_CHART_TYPE.COLUMN_CLUSTERED)

        x, y, cx, cy = MARGIN, Inches(2.0), SLIDE_W - 2 * MARGIN, Inches(4.7)
        graphic_frame = slide.shapes.add_chart(xl_type, x, y, cx, cy, chart_data)
        chart = graphic_frame.chart
        chart.has_legend = chart_type == "pie"
        try:
            chart.font.size = Pt(13)
            chart.font.name = BODY_FONT
            chart.font.color.rgb = CREAM
        except Exception:
            pass
    else:
        img_path = slide_data.get("_chartImagePath") or generate_chart_image(slide_data, tmp_dir)
        slide.shapes.add_picture(img_path, MARGIN, Inches(2.0), width=SLIDE_W - 2 * MARGIN)


def _add_image_slide(prs, slide_data, index, total, tmp_dir):
    slide = _blank_slide(prs)
    _eyebrow(slide, f"{index + 1:02d}")

    tb = _textbox(slide, MARGIN, Inches(0.95), SLIDE_W - 2 * MARGIN, Inches(0.9))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 30, CREAM, bold=True)

    img_path = slide_data.get("_imagePath") or generate_image(
        slide_data.get("imagePrompt", slide_data.get("title", "")), tmp_dir
    )
    pic_height = Inches(4.1)
    slide.shapes.add_picture(img_path, MARGIN, Inches(2.0), height=pic_height)

    if slide_data.get("caption"):
        cap = _textbox(slide, MARGIN, Inches(6.3), SLIDE_W - 2 * MARGIN, Inches(0.5))
        _single_para(cap, slide_data["caption"], LABEL_FONT, 12, MUTED)


def _add_closing_slide(prs, slide_data, index, total):
    slide = _blank_slide(prs)
    _eyebrow(slide, "THANK YOU")

    tb = _textbox(slide, MARGIN, Inches(2.6), SLIDE_W - 2 * MARGIN, Inches(1.3))
    _single_para(tb, slide_data.get("title", ""), HEAD_FONT, 38, CREAM, bold=True)

    bullets = slide_data.get("bullets") or []
    if bullets:
        body = _textbox(slide, MARGIN, Inches(4.0), SLIDE_W - 2 * MARGIN, Inches(2))
        tf = body.text_frame
        tf.word_wrap = True
        for i, bullet in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(10)
            _set_run(p, f"{i + 1:02d}   ", LABEL_FONT, 12, MUTED, bold=True)
            _set_run(p, bullet, BODY_FONT, 16, CREAM)

    footer = _textbox(slide, MARGIN, SLIDE_H - Inches(0.7), Inches(3), Inches(0.4))
    _single_para(footer, "DRAFT — END", LABEL_FONT, 11, MUTED)


LAYOUT_BUILDERS = {
    "title": lambda prs, s, i, t, tmp: _add_title_slide(prs, s, i, t),
    "section": lambda prs, s, i, t, tmp: _add_section_slide(prs, s, i, t),
    "bullets": lambda prs, s, i, t, tmp: _add_bullets_slide(prs, s, i, t),
    "twoColumn": lambda prs, s, i, t, tmp: _add_two_column_slide(prs, s, i, t),
    "quote": lambda prs, s, i, t, tmp: _add_quote_slide(prs, s, i, t),
    "chart": lambda prs, s, i, t, tmp: _add_chart_slide(prs, s, i, t, tmp),
    "image": lambda prs, s, i, t, tmp: _add_image_slide(prs, s, i, t, tmp),
    "closing": lambda prs, s, i, t, tmp: _add_closing_slide(prs, s, i, t),
}


def build_pptx(deck: dict, output_dir: str) -> str:
    """Build a .pptx from deck JSON, return the saved file path."""
    os.makedirs(output_dir, exist_ok=True)

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    slides = deck.get("slides", [])
    total = len(slides)
    for i, slide_data in enumerate(slides):
        layout = slide_data.get("layout", "bullets")
        builder = LAYOUT_BUILDERS.get(layout, LAYOUT_BUILDERS["bullets"])
        builder(prs, slide_data, i, total, output_dir)

    filename = f"deck_{uuid.uuid4().hex[:10]}.pptx"
    path = os.path.join(output_dir, filename)
    prs.save(path)
    return path
