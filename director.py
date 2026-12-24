"""AI editorial planning with validated source timecodes."""
from ai_provider import plan
from timeline import validate_cuts, remap_words
from media import probe
from source_analysis import analyze_sources
from agent_knowledge import get_agent_policy, get_knowledge_sources

async def direct(sources, speech, references, instructions=""):
    durations=[float((await probe(s))["format"]["duration"]) for s in sources]
    visual=await analyze_sources(sources)
    result=await plan(
        "Create an editorial timeline using the reference style and source transcripts. Return JSON with cuts (source integer, start and end seconds), rationale, motion briefs, sound briefs, and scene_briefs (one per cut; each has a concise headline of at most 65 characters and supporting_image set to none unless a relevant asset is actually present in the supplied reference/source material). Preserve complete spoken words. Prefer well-framed, well-lit shots based on visual observations; do not claim unsampled frames were inspected. Do not invent footage, names, numbers, allegations, visual assets, or claim visual stability without evidence. Headlines must be supported by the supplied transcript and must preserve uncertainty for allegations or ongoing investigations.",
        {"durations":durations,"transcripts":speech["source_transcripts"],
         "candidate_cuts":speech["cuts"],"references":references,"visual_observations":visual,
         "user_instructions":instructions,
         "agent_policy":get_agent_policy(),
         "approved_knowledge_sources":get_knowledge_sources(),
         "constraints":{"motion_enabled":False,"do_not_invent_evidence":True,
                        "preserve_original_speech":True}})
    cuts=validate_cuts(result["cuts"],durations)
    words=[]
    for i,transcript in enumerate(speech["source_transcripts"]):
        words.extend(remap_words(transcript,cuts,i))
    return {**result,"cuts":cuts,"words":sorted(words,key=lambda w:w["start"])}
