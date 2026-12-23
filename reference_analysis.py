"""Analyze locally available reference videos using the configured vision provider."""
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
        for i, t in enumerate(timestamps):
            frame = Path(tmp) / f"{i:02d}.jpg"
            await command("ffmpeg","-nostdin","-v","error","-ss",t,"-i",str(path),
                          "-frames:v","1","-vf","scale=640:-2","-y",str(frame))
            if frame.exists():
                frames.append((t,frame))
        if not frames:
            raise RuntimeError("No reference frames extracted")
        result = await plan(
            "Analyze sampled reference frames. Identify typography, color palette, layout, visual hierarchy, shot changes and likely animation motifs. Distinguish observations from hypotheses. Do not infer audio or exact motion from still frames.",
            {"duration":duration,"timestamps":[t for t,_ in frames]},
            [p for _,p in frames])
    return {"reference":path.name,"sample_count":len(frames),"analysis":result,
            "limitations":["Sampled still frames only; audio and continuous motion not analyzed"]}

async def analyze_folder(folder):
    folder = Path(folder)
    if not folder.is_dir():
        raise ValueError("Reference folder must be available locally")
    paths = sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in {".mp4",".mov",".mkv",".webm"})
    if not paths:
        raise ValueError("No reference videos available")
    return {"references":[await analyze_reference(p) for p in paths]}
