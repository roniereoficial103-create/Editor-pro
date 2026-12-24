"""Analyze optional local reference videos; knowledge banks remain the method source."""
from pathlib import Path
from tempfile import TemporaryDirectory
from media import probe, command
from ai_provider import plan


async def analyze_reference(path):
    path = Path(path)
    metadata = await probe(str(path))
    duration = float(metadata["format"]["duration"])
    if duration <= 0:
        raise ValueError("Empty reference")
    with TemporaryDirectory(prefix="editor-reference-") as tmp:
        frames = []
        timestamps = [duration * (i + .5) / 12 for i in range(12)]
        for i, timestamp in enumerate(timestamps):
            frame = Path(tmp) / f"{i:02d}.jpg"
            await command("ffmpeg", "-nostdin", "-v", "error", "-ss", timestamp,
                          "-i", str(path), "-frames:v", "1", "-vf", "scale=640:-2",
                          "-y", str(frame))
            if frame.exists():
                frames.append((timestamp, frame))
        if not frames:
            raise RuntimeError(f"No frames extracted from reference: {path.name}")
        result = await plan(
            "Analyze sampled reference frames. Identify visual hierarchy, typography, "
            "palette and composition. Distinguish observations from hypotheses; "
            "do not infer audio or continuous motion from still frames.",
            {"duration": duration, "timestamps": [t for t, _ in frames]},
            [p for _, p in frames])
    return {"reference": path.name, "sample_count": len(frames), "analysis": result,
            "limitations": ["Sampled still frames only; audio and continuous motion not analyzed"]}


async def analyze_folder(folder):
    if folder is None or str(folder).strip() == "":
        return {"references": [], "status": "no_external_reference_media",
                "note": "No local reference videos supplied; use only the two approved knowledge banks and source footage."}
    path = Path(folder).expanduser().resolve()
    if not path.is_dir():
        raise ValueError(f"Reference folder does not exist or is not a directory: {path}")
    paths = sorted(p for p in path.rglob("*") if p.is_file()
                   and p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"})
    if not paths:
        return {"references": [], "status": "empty_reference_folder",
                "note": "No reference videos found; do not infer a visual style from missing files."}
    return {"references": [await analyze_reference(p) for p in paths],
            "status": "analyzed"}
