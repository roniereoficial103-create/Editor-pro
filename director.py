"""AI editorial planning with validated source timecodes."""
from ai_provider import plan
from timeline import validate_cuts, remap_words
from media import probe

async def direct(sources, speech, references, instructions=""):
    durations=[float((await probe(s))["format"]["duration"]) for s in sources]
    result=await plan(
        "Create an editorial timeline using the reference style and source transcripts. Return JSON with cuts (source integer, start and end seconds), rationale, motion briefs and sound briefs. Preserve complete spoken words. Do not invent footage or claim visual stability without evidence.",
        {"durations":durations,"transcripts":speech["source_transcripts"],
         "candidate_cuts":speech["cuts"],"references":references,
         "user_instructions":instructions})
    cuts=validate_cuts(result["cuts"],durations)
    words=[]
    for i,transcript in enumerate(speech["source_transcripts"]):
        words.extend(remap_words(transcript,cuts,i))
    return {**result,"cuts":cuts,"words":sorted(words,key=lambda w:w["start"])}
