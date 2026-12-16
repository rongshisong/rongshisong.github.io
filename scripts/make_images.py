#!/usr/bin/env python3
"""Generate the share card and favicons from the local portrait and fonts.

This script is optional: the generated files are committed, and the site build
does not depend on it.  It keeps the visual identity reproducible when the
portrait or typography changes.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
ASSETS = ROOT / "assets" / "img"
FONT_DIR = SOURCES / "fonts_ttf"

PAPER = "#f5f1e9"
INK = "#1d1d1b"
MUTED = "#6c665c"
ACCENT = "#2f4a3b"
RULE = "#d8d0c2"
CREAM = "#f8f4ec"


def font(name: str, size: int, weight: int, opsz: int | None = None):
    face = ImageFont.truetype(str(FONT_DIR / name), size)
    if "Newsreader" in name:
        face.set_variation_by_axes([weight, opsz or 72])
    else:
        face.set_variation_by_axes([100, weight])
    return face


def draw_tracked(draw, xy, text, face, fill, tracking=0.0, anchor="ls"):
    x, y = xy
    if anchor.endswith("s"):
        for char in text:
            draw.text((x, y), char, font=face, fill=fill, anchor="ls")
            x += face.getlength(char) + tracking
    else:
        for char in text:
            draw.text((x, y), char, font=face, fill=fill, anchor=anchor)
            x += face.getlength(char) + tracking


def tracked_width(text, face, tracking=0.0):
    return sum(face.getlength(char) for char in text) + max(0, len(text) - 1) * tracking


def fit_font(texts, name, max_size, min_size, max_width, weight=400, opsz=72):
    size = max_size
    while size > min_size:
        face = font(name, size, weight, opsz)
        if all(face.getlength(text) <= max_width for text in texts):
            return face
        size -= 2
    return font(name, min_size, weight, opsz)


def make_og_card():
    width, height = 1200, 630
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)

    # Shared card palette is deliberately close to the site's editorial system.
    eyebrow = font("InstrumentSans.ttf", 21, 560)
    draw_tracked(
        draw,
        (80, 92),
        "A PURSUER OF LIGHT AND VISION",
        eyebrow,
        ACCENT,
        tracking=2.2,
    )

    # Portrait with a narrow paper mat and a soft, low-contrast shadow.
    portrait = Image.open(SOURCES / "scholar_photo_250.jpg").convert("RGB")
    portrait = portrait.resize((300, 300), Image.Resampling.LANCZOS)
    frame_x, frame_y, mat = 792, 88, 14
    frame_w = 300 + mat * 2
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        (frame_x, frame_y + 12, frame_x + frame_w, frame_y + frame_w + 12),
        radius=3,
        fill=(30, 28, 24, 60),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle(
        (frame_x, frame_y, frame_x + frame_w, frame_y + frame_w),
        fill=CREAM,
        outline=RULE,
        width=1,
    )
    canvas.paste(portrait, (frame_x + mat, frame_y + mat))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle(
        (frame_x + mat - 1, frame_y + mat - 1, frame_x + mat + 300, frame_y + mat + 300),
        outline="#cfc6b6",
        width=1,
    )

    # Name: the same two-line serif / italic construction as the hero.
    left, right = 80, frame_x - 48
    max_name_width = right - left
    name_face = fit_font(
        ["Shisong", "Rong"],
        "Newsreader.ttf",
        146,
        96,
        max_name_width,
        weight=400,
        opsz=72,
    )
    name_face_italic = fit_font(
        ["Rong"],
        "Newsreader-Italic.ttf",
        146,
        96,
        max_name_width,
        weight=400,
        opsz=72,
    )
    name_size = name_face.size
    baseline_one = 264
    baseline_two = baseline_one + int(name_size * 0.93)
    draw.text((left, baseline_one), "Shisong", font=name_face, fill=INK, anchor="ls")
    draw.text((left, baseline_two), "Rong", font=name_face_italic, fill=ACCENT, anchor="ls")

    rule_y = 457
    draw.line((80, rule_y, 1120, rule_y), fill=RULE, width=1)

    role = font("InstrumentSans.ttf", 26, 540)
    org = font("InstrumentSans.ttf", 22, 430)
    small = font("InstrumentSans.ttf", 20, 430)
    draw.text(
        (80, 508),
        "Research Scientist · Ocular Genomics Institute",
        font=role,
        fill=INK,
        anchor="ls",
    )
    draw.text(
        (80, 544),
        "Mass Eye and Ear · Harvard Medical School",
        font=org,
        fill=MUTED,
        anchor="ls",
    )
    draw_tracked(draw, (80, 592), "rongshisong.github.io", small, MUTED, tracking=0.9)
    draw.text((1120, 592), "Wellness · Vision · Eye Care", font=small, fill=MUTED, anchor="rs")

    ASSETS.mkdir(parents=True, exist_ok=True)
    canvas.save(ASSETS / "og-card.jpg", "JPEG", quality=93, optimize=True, subsampling=0)


def make_favicons():
    size = 512
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((0, 0, size, size), radius=108, fill=ACCENT)
    face = ImageFont.truetype(str(FONT_DIR / "Newsreader.ttf"), 300)
    face.set_variation_by_axes([600, 72])
    draw.text((size / 2, size / 2 - 4), "SR", font=face, fill=CREAM, anchor="mm")

    canvas.resize((32, 32), Image.Resampling.LANCZOS).save(ASSETS / "favicon-32.png")
    canvas.resize((180, 180), Image.Resampling.LANCZOS).save(
        ASSETS / "apple-touch-icon.png"
    )
    # Opaque square variant for platforms that do not mask transparent corners.
    opaque = Image.new("RGB", (size, size), PAPER)
    opaque.paste(canvas, (0, 0), canvas)
    opaque.resize((180, 180), Image.Resampling.LANCZOS).save(
        ASSETS / "apple-touch-icon.png"
    )
    (ASSETS / "favicon.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="13" fill="#2f4a3b"/>
  <text x="32" y="43" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif"
        font-size="32" letter-spacing="-1" fill="#f8f4ec">SR</text>
</svg>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    make_og_card()
    make_favicons()
    print("Wrote assets/img/og-card.jpg and favicons.")
