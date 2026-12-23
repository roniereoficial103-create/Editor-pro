"""Collect visual evidence from source footage for editorial planning."""
from pathlib import Path
from tempfile import TemporaryDirectory
from media import probe, command
from ai_provider import plan

async def analyze_sources(sources):
    results=[]
    for index,source in enumerate(sources):
        meta=await probe(source)
        duration=float(meta["format"]["duration"])
        if duration<=0:
            raise ValueError("Invalid source duration")
        with TemporaryDirectory(prefix="editor-source-") as tmp:
            frames=[]
            times=[]
            for i in range(10):
                t=duration*(i+.5)/10
                frame=Path(tmp)/f"{i:02d}.jpg"
                await command("ffmpeg","-nostdin","-v","error","-ss",t,"-i",source,"-frames:v","1","-vf","scale=640:-2","-y",frame)
                if frame.exists():
                    frames.append(frame)
                    times.append(t)
            if not frames:
                raise RuntimeError("No source frames")
            observations=await plan("Identify framing, visible subjects, composition, potential face cropping, lighting and useful visual content at each sampled timestamp. Do not infer stabilization or continuous motion from still frames.",{"source":index,"timestamps":times,"duration":duration},frames)
            results.append({"source":index,"timestamps":times,"observations":observations})
    return results
