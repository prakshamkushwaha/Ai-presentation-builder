"""
Renders a chart slide's data as a PNG using matplotlib.

Kept deliberately simple: one chart per call, transparent background,
sized for a widescreen slide's content area. Used by both the pptx and
pdf exporters so charts look identical in either output.
"""

import os
import uuid

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Matches the app's black / off-white palette so charts don't look bolted-on.
INK = "#FAFAFA"
MUTED = "#8A8A83"
CREAM = "#FAFAFA"
LINE = "#3A3A3A"
PALETTE = [CREAM, "#D0D0D0", "#8A8A83", "#5A5A54"]


def generate_chart_image(slide: dict, output_dir: str) -> str:
    """Render slide's chart fields to a PNG file, return the file path."""
    os.makedirs(output_dir, exist_ok=True)

    chart_type = (slide.get("chartType") or "bar").lower()
    categories = slide.get("categories") or []
    values = slide.get("seriesValues") or []
    series_name = slide.get("seriesName") or ""

    if not categories or not values or len(categories) != len(values):
        categories = categories or ["A", "B", "C"]
        values = values if len(values) == len(categories) else [1] * len(categories)

    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=150)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")

    if chart_type == "pie":
        ax.pie(
            values,
            labels=categories,
            colors=PALETTE * (len(categories) // len(PALETTE) + 1),
            autopct="%1.0f%%",
            textprops={"fontsize": 11, "color": INK},
        )
        ax.axis("equal")
    elif chart_type == "line":
        ax.plot(categories, values, color=CREAM, marker="o", linewidth=2.5)
        ax.set_title(series_name, fontsize=12, color=MUTED, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color(LINE)
        ax.tick_params(colors=INK, labelsize=11)
        ax.grid(axis="y", color=LINE, linewidth=0.8)
    else:  # bar
        bars = ax.bar(categories, values, color=CREAM, width=0.55)
        ax.set_title(series_name, fontsize=12, color=MUTED, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color(LINE)
        ax.tick_params(colors=INK, labelsize=11)
        ax.grid(axis="y", color=LINE, linewidth=0.8)
        for b in bars:
            h = b.get_height()
            ax.annotate(
                f"{h:g}",
                (b.get_x() + b.get_width() / 2, h),
                textcoords="offset points",
                xytext=(0, 4),
                ha="center",
                fontsize=10,
                color=INK,
            )

    fig.tight_layout()
    filename = f"chart_{uuid.uuid4().hex[:10]}.png"
    path = os.path.join(output_dir, filename)
    fig.savefig(path, transparent=True)
    plt.close(fig)
    return path
