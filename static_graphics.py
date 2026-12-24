"""Render deterministic static editorial overlays with Pillow.

The overlays are deliberately restrained: they add paper texture, torn edges,
editorial labels and red accents while keeping the presenter area unobstructed.
They are still frames, not animated motion graphics.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random


def _font(size, bold=True):
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _wrap_text(draw, text, font, max_width, max_lines=3):
    """Wrap headline by measured pixel width and cap it without word splitting."""
    words = str(text or "").strip().upper().split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textbbox((0, 0), last + "…", font=font)[2] > max_width:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = (last.rstrip() + "…") if last else "…"
    return "\n".join(lines)


def create_overlay(destination, scene_number, width=2160, height=3840,
                   accent="#E32636", label=None):
    """Create one transparent, full-frame PNG overlay and return its path."""
    if width < 320 or height < 320:
        raise ValueError("Canvas must be at least 320x320")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    rng = random.Random(int(scene_number) * 7919 + width + height)

    # Small paper grain near the perimeter only; the presenter stays clear.
    for _ in range(max(120, width * height // 18000)):
        edge = rng.choice(("top", "bottom", "left", "right"))
        if edge == "top":
            x, y = rng.randrange(width), rng.randrange(0, int(height * .10))
        elif edge == "bottom":
            x, y = rng.randrange(width), rng.randrange(int(height * .90), height)
        elif edge == "left":
            x, y = rng.randrange(0, int(width * .07)), rng.randrange(height)
        else:
            x, y = rng.randrange(int(width * .93), width), rng.randrange(height)
        alpha = rng.randrange(8, 24)
        draw.point((x, y), fill=(245, 245, 245, alpha))

    # Top editorial rule and compact issue marker.
    margin = int(width * .065)
    rule_y = int(height * .075)
    draw.rectangle((margin, rule_y, width - margin, rule_y + max(5, width // 500)),
                   fill=(245, 245, 245, 185))
    tag_w, tag_h = int(width * .34), int(height * .045)
    tag_x, tag_y = width - margin - tag_w, rule_y + int(height * .018)
    draw.rectangle((tag_x, tag_y, tag_x + tag_w, tag_y + tag_h),
                   fill=(9, 9, 9, 218), outline=(245, 245, 245, 160),
                   width=max(2, width // 900))
    tag_font = _font(max(18, width // 42))
    draw.text((tag_x + int(tag_w * .07), tag_y + int(tag_h * .18)),
              f"EDITORIAL  /  {int(scene_number):02d}",
              font=tag_font, fill=(245, 245, 245, 245))

    # Torn-paper plate with measured multi-line headline; no word is silently cut.
    left, top = margin, int(height * .75)
    plate_w, plate_h = int(width * .66), int(height * .17)
    points = [(left, top + 18), (left + 26, top + 8),
              (left + 48, top + 19), (left + 75, top + 5),
              (left + plate_w, top + 12), (left + plate_w - 10, top + plate_h),
              (left + 5, top + plate_h - 7)]
    draw.polygon(points, fill=(238, 236, 230, 232))
    red_w = max(12, int(width * .012))
    draw.rectangle((left, top + int(plate_h * .15),
                    left + red_w, top + int(plate_h * .85)),
                   fill=accent)
    text = (label or f"CENA {int(scene_number):02d}").strip()
    text_size = max(22, width // 27)
    text_font = _font(text_size)
    text_x = left + int(width * .035)
    text_y = top + int(plate_h * .16)
    max_text_width = plate_w - int(width * .075)
    wrapped = _wrap_text(draw, text, text_font, max_text_width, max_lines=3)
    draw.multiline_text((text_x, text_y), wrapped, font=text_font,
                        fill=(12, 12, 12, 255),
                        spacing=max(4, text_size // 7), align="left")

    # A small red registration mark at the lower-right edge.
    mark = int(width * .035)
    draw.rectangle((width - margin - mark, int(height * .91),
                    width - margin, int(height * .91) + max(8, width // 180)),
                   fill=accent)
    image.save(destination, format="PNG", optimize=True)
    return str(destination)
