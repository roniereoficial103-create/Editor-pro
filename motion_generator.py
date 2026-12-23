"""Generate transparent typography motion assets from validated briefs."""
import asyncio
import json
import math
import re
from pathlib import Path

async def generate(briefs,output,duration):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    project=Path(__file__).resolve().parent/"remotion"
    executable=project/"node_modules"/".bin"/"remotion"
    if not executable.exists():
        raise RuntimeError("Install Remotion dependencies first")
    layers=[]
    for i,brief in enumerate(briefs):
        start,end=float(brief["start"]),float(brief["end"])
        if not (math.isfinite(start) and math.isfinite(end) and 0<=start<end<=duration and 1<=end-start<=30):
            raise ValueError("Motion duration must be between 1 and 30 seconds within timeline")
        title=str(brief["title"])
        subtitle=str(brief.get("subtitle",""))
        accent=str(brief.get("accent","#D9F542"))
        if len(title)>65 or len(subtitle)>100 or not re.fullmatch(r"#[0-9a-fA-F]{6}",accent):
            raise ValueError("Invalid motion text or accent")
        props=output/f"motion-{i:03d}.json"
        props.write_text(json.dumps({"title":title,"subtitle":subtitle,"accent":accent,"frames":round((end-start)*30)}),encoding="utf-8")
        clip=output/f"motion-{i:03d}.webm"
        process=await asyncio.create_subprocess_exec(str(executable),"render","src/index.ts","Motion",str(clip),
            "--codec=vp9","--pixel-format=yuva420p","--image-format=png",f"--props={props}",cwd=project)
        if await process.wait():
            raise RuntimeError("Remotion rendering failed")
        layers.append({"path":str(clip),"start":start,"end":end})
    return layers
