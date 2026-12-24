"""Static editorial art-direction agent.

Produces deterministic, render-ready layout instructions without animation.
The downstream compositor can consume this schema in a later implementation.
"""
from copy import deepcopy

STATIC_EDITORIAL = {
    "id": "static-editorial",
    "name": "Colagem editorial estática",
    "canvas": {"width": 2160, "height": 3840, "fps": 30},
    "palette": {
        "background": "#090909",
        "foreground": "#F5F5F5",
        "accent": "#E32636",
        "secondary": "#BDBDBD",
    },
    "composition": {
        "format": "vertical-collage",
        "background_texture": "subtle-black-paper",
        "paper_edges": "torn-paper",
        "presenter": "dominant-cutout",
        "support_images": "black-and-white",
        "graphic_accents": "red",
        "typography": "large-bold-editorial",
        "face_safe_area": True,
    },
    "motion_enabled": False,
    "animation": "none",
}


def get_style_profile(name="static"):
    """Return an isolated profile so callers cannot mutate global defaults."""
    normalized = str(name).strip().lower()
    if normalized in {"static", "editorial", "static-editorial"}:
        return deepcopy(STATIC_EDITORIAL)
    raise ValueError(f"Unsupported style profile: {name}")


def build_art_direction(direction, style="static"):
    """Translate the director's cuts into static scene composition briefs."""
    profile = get_style_profile(style)
    cuts = direction.get("cuts")
    if not isinstance(cuts, list) or not cuts:
        raise ValueError("Director must provide a non-empty cuts list")

    scenes = []
    for index, cut in enumerate(cuts):
        if not isinstance(cut, dict):
            raise ValueError(f"Invalid cut at index {index}")
        start, end = float(cut["start"]), float(cut["end"])
        if start < 0 or end <= start:
            raise ValueError(f"Invalid cut interval at index {index}")
        scenes.append({
            "scene": index + 1,
            "source": cut["source"],
            "source_start": start,
            "source_end": end,
            "layout": "presenter-led-editorial-collage",
            "headline": "",
            "supporting_image": "monochrome-if-needed",
            "paper_layer": "torn-edge",
            "accent_color": profile["palette"]["accent"],
            "static_only": True,
            "notes": [
                "Keep the presenter visually dominant.",
                "Do not cover the face or important gestures.",
                "Use large, high-contrast typography sparingly.",
                "Use red only for emphasis and graphic accents.",
            ],
        })
    return {"style": profile, "scenes": scenes, "rendered": False,
            "status": "design-spec-ready",
            "next_step": "Implement static layer renderer and visual QA."}
