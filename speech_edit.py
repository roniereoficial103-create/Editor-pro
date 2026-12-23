"""Generate speech-safe cuts from actual source audio."""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from editor import transcribe
from media import probe
from timeline import speech_ranges, remap_words

async def plan_speech(sources, model="small", language="pt"):
    cuts=[]
    transcripts=[]
    for index,source in enumerate(sources):
        meta=await probe(source)
        duration=float(meta["format"]["duration"])
        if any(s["codec_type"]=="audio" for s in meta["streams"]):
            with TemporaryDirectory(prefix="editor-speech-") as tmp:
                words=await asyncio.to_thread(transcribe,Path(source),Path(tmp),model,language)
        else:
            words=[]
        transcripts.append(words)
        for start,end in speech_ranges(words,duration):
            cuts.append({"source":index,"start":start,"end":end})
    captions=[]
    for index,words in enumerate(transcripts):
        captions.extend(remap_words(words,cuts,index))
    return {"cuts":cuts,"words":sorted(captions,key=lambda w:w["start"]),
            "source_transcripts":transcripts}
