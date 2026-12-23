"""Render existing ASS caption style over a synchronized timeline."""
from pathlib import Path
from tempfile import TemporaryDirectory
from editor import caption_chunks, write_ass
from media import command, probe

async def render_captions(source,destination,words):
    source=Path(source).resolve()
    destination=Path(destination).resolve()
    if source==destination:
        raise ValueError("Output must differ from input")
    metadata=await probe(str(source))
    video=next(s for s in metadata["streams"] if s["codec_type"]=="video")
    if not words:
        import shutil
        shutil.copyfile(source,destination)
        return {"path":str(destination),"caption_count":0}
    chunks=caption_chunks(words)
    with TemporaryDirectory(prefix="editor-captions-") as tmp:
        ass=Path(tmp)/"captions.ass"
        write_ass(chunks,ass,video["width"],video["height"])
        await command("ffmpeg","-nostdin","-v","error","-y","-i",source,
                      "-vf",f"ass='{ass}'","-map","0:v:0","-map","0:a:0?",
                      "-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p",
                      "-c:a","copy","-movflags","+faststart",destination)
    return {"path":str(destination),"caption_count":len(chunks)}
