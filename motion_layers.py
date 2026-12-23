"""Composite externally rendered transparent motion clips without modifying source layers."""
import math
from pathlib import Path
from media import command, probe

async def composite(source,destination,layers):
    source=Path(source).resolve()
    destination=Path(destination).resolve()
    if source==destination:
        raise ValueError("Output must differ from input")
    meta=await probe(str(source))
    duration=float(meta["format"]["duration"])
    args=["ffmpeg","-nostdin","-v","error","-y","-i",source]
    filters=["[0:v]setpts=PTS-STARTPTS[base]"]
    previous="base"
    for i,layer in enumerate(layers,1):
        start,end=float(layer["start"]),float(layer["end"])
        if not (math.isfinite(start) and math.isfinite(end) and 0<=start<end<=duration):
            raise ValueError("Invalid motion timing")
        asset=Path(layer["path"]).resolve(strict=True)
        args+=["-i",asset]
        filters.append(f"[{i}:v]format=rgba,setpts=PTS-STARTPTS+{start}/TB[m{i}]")
        filters.append(f"[{previous}][m{i}]overlay=x=0:y=0:eof_action=pass:repeatlast=0:enable='between(t,{start},{end})'[v{i}]")
        previous=f"v{i}"
    args+=["-filter_complex",";".join(filters),"-map",f"[{previous}]","-map","0:a:0?",
           "-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p",
           "-c:a","copy","-movflags","+faststart",destination]
    await command(*args)
    return {"path":str(destination),"layers":len(layers)}
