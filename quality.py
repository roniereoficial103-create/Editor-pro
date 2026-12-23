"""Objective technical checks; editorial approval remains a separate task."""
from pathlib import Path
from fractions import Fraction
from media import probe, command

async def inspect_render(path, expected_duration=None, require_audio=True, vertical=True):
    path = Path(path)
    if not path.is_file() or not path.stat().st_size:
        return {"technical_pass": False, "defects": ["Missing or empty render"]}
    data = await probe(str(path))
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    defects = []
    if not video:
        defects.append("Missing video stream")
    else:
        target = (2160,3840) if vertical else (3840,2160)
        if (video.get("width"), video.get("height")) != target:
            defects.append("Incorrect output dimensions")
        try:
            if abs(float(Fraction(video["avg_frame_rate"]))-30) > 0.01:
                defects.append("Incorrect frame rate")
        except (KeyError, ValueError, ZeroDivisionError):
            defects.append("Unknown frame rate")
    if require_audio and not audio:
        defects.append("Missing audio stream")
    duration = float(data.get("format",{}).get("duration",0))
    if duration <= 0:
        defects.append("Invalid duration")
    if expected_duration is not None and abs(duration-expected_duration)>0.25:
        defects.append("Duration differs from timeline")
    try:
        await command("ffmpeg","-nostdin","-v","error","-xerror","-i",str(path),"-f","null","-")
    except RuntimeError:
        defects.append("Decode failure")
    return {"technical_pass": not defects, "approved": False,
            "editorial_review_required": True, "defects": defects, "duration": duration}
