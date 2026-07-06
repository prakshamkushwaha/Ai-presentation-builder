"""
Produces the image used by 'image' layout slides.

No image-generation API is wired up by default — this draws a clean
placeholder (gradient + the image prompt as a caption) so the pipeline
works end to end out of the box. Swap `generate_image` below for a call
to a real provider (e.g. an image API from OpenAI, Stability, or
Google) when you're ready; keep the same signature (prompt, output_dir)
-> file path so ppt_generator.py and pdf_generator.py don't need to change.
"""

import os
import textwrap
import uuid

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1600, 900

TOP_COLOR = (35, 33, 28)      # near-black warm charcoal
BOTTOM_COLOR = (0, 0, 0)      # black
TEXT_COLOR = (250, 250, 250)  # off-white


def _load_font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _gradient(width, height, top, bottom):
    base = Image.new("RGB", (width, height), top)
    draw = ImageDraw.Draw(base)
    for y in range(height):
        t = y / max(height - 1, 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    return base


def generate_image(prompt: str, output_dir: str) -> str:
    """Create a placeholder image for `prompt`, return the saved file path."""
    os.makedirs(output_dir, exist_ok=True)

    img = _gradient(WIDTH, HEIGHT, TOP_COLOR, BOTTOM_COLOR)
    draw = ImageDraw.Draw(img)

    # subtle grid texture, echoing the app's noise-overlay motif
    grid_color = (50, 48, 42)
    step = 80
    for x in range(0, WIDTH, step):
        draw.line([(x, 0), (x, HEIGHT)], fill=grid_color, width=1)
    for y in range(0, HEIGHT, step):
        draw.line([(0, y), (WIDTH, y)], fill=grid_color, width=1)

    label_font = _load_font(28)
    caption_font = _load_font(46)

    draw.text((60, 50), "IMAGE PLACEHOLDER", font=label_font, fill=TEXT_COLOR)

    wrapped = textwrap.fill(prompt or "Untitled image", width=28)
    lines = wrapped.split("\n")
    total_h = len(lines) * 58
    y = (HEIGHT - total_h) / 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=caption_font)
        w = bbox[2] - bbox[0]
        draw.text(((WIDTH - w) / 2, y), line, font=caption_font, fill=TEXT_COLOR)
        y += 58

    filename = f"image_{uuid.uuid4().hex[:10]}.png"
    path = os.path.join(output_dir, filename)
    img.save(path)
    return path
