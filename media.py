"""Local media engine. Requires ffmpeg and ffprobe on PATH."""
import asyncio
import json
from pathlib import Path

async def command(*args):
    p = await asyncio.create_subprocess_exec(*map(str,args), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    out, err = await p.communicate()
    if p.returncode:
        raise RuntimeError(err.decode(errors="replace")[-4000:])
    return out.decode(errors="replace")

async def probe(source):
    return json.loads(await command("ffprobe","-v","error","-show_format","-show_streams","-of","json",source))

async def render_segment(source, destination, start, end, vertical=True, grade=None):
    if not 0 <= start < end:
        raise ValueError("Invalid segment boundaries")
    width,height = (2160,3840) if vertical else (3840,2160)
    filters = []
    if grade:
        filters.append(grade)
    filters += [f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2",
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2","setsar=1","fps=30"]
    await command("ffmpeg","-nostdin","-y","-ss",start,"-i",source,"-t",end-start,
                  "-map","0:v:0","-map","0:a:0?","-vf",",".join(filters),
                  "-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p",
                  "-c:a","aac","-ar","48000","-ac","2","-movflags","+faststart",destination)
    return str(destination)

async def normalize_audio(source,destination):
    await command("ffmpeg","-nostdin","-y","-i",source,"-map","0:v:0","-map","0:a:0",
                  "-c:v","copy","-af","loudnorm=I=-16:TP=-1.5:LRA=11",
                  "-c:a","aac","-b:a","192k",destination)
    return str(destination)

async def preview(source,destination):
    await command("ffmpeg","-nostdin","-y","-i",source,"-vf","scale=-2:960",
                  "-c:v","libx264","-preset","fast","-crf","24","-c:a","aac",
                  "-movflags","+faststart",destination)
    return str(destination)
