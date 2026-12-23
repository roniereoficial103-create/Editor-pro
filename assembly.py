"""Render validated cuts into a single normalized MP4."""
from pathlib import Path
from tempfile import TemporaryDirectory
from media import command, probe
from timeline import validate_cuts

async def assemble(sources,cuts,destination,vertical=True):
    metadata=[await probe(s) for s in sources]
    cuts=validate_cuts(cuts,[float(m["format"]["duration"]) for m in metadata])
    width,height=(2160,3840) if vertical else (3840,2160)
    destination=Path(destination).resolve()
    destination.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix="editor-assembly-") as tmp:
        tmp=Path(tmp)
        names=[]
        for i,cut in enumerate(cuts):
            idx=cut["source"]
            duration=cut["end"]-cut["start"]
            has_audio=any(s["codec_type"]=="audio" for s in metadata[idx]["streams"])
            target=tmp/f"segment{i:05d}.mp4"
            args=["ffmpeg","-nostdin","-v","error","-y","-ss",cut["start"],"-i",sources[idx]]
            if not has_audio:
                args+=["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
            args+=["-t",duration,"-map","0:v:0","-map","0:a:0" if has_audio else "1:a:0",
                "-vf",f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                "-af","apad","-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p",
                "-c:a","aac","-ar","48000","-ac","2",str(target)]
            await command(*args)
            names.append(target.name)
        manifest=tmp/"concat.txt"
        manifest.write_text("".join("file '"+n+"'\n" for n in names),encoding="utf-8")
        await command("ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","1","-i",manifest,
                      "-c","copy","-movflags","+faststart",destination)
    return {"path":str(destination),"duration":sum(c["end"]-c["start"] for c in cuts),"cuts":cuts}
