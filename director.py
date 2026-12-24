"""AI editorial planning with validated source timecodes and knowledge rules."""
from ai_provider import plan
from timeline import validate_cuts, remap_words
from media import probe
from source_analysis import analyze_sources
from agent_knowledge import build_system_rules
from editing_brain import build_editing_strategy, director_goal


async def direct(sources, speech, references, instructions="",
                 style="static", motion_requested=False):
    durations = [float((await probe(s))["format"]["duration"]) for s in sources]
    visual = await analyze_sources(sources)
    strategy = build_editing_strategy(
        sources=sources,
        durations=durations,
        speech=speech,
        visual=visual,
        references=references,
        instructions=instructions,
        style=style,
        motion_requested=motion_requested,
    )
    result = await plan(
        director_goal(strategy),
        {
            "durations": durations,
            "transcripts": speech["source_transcripts"],
            "candidate_cuts": speech["cuts"],
            "references": references,
            "visual_observations": visual,
            "user_instructions": instructions,
            "editing_strategy": strategy,
            "knowledge": build_system_rules(),
        })
    cuts = validate_cuts(result.get("cuts"), durations)
    briefs = result.get("scene_briefs", [])
    if not isinstance(briefs, list):
        raise ValueError("scene_briefs must be a list")
    if len(briefs) not in (0, len(cuts)):
        raise ValueError("scene_briefs must contain exactly one brief per cut")
    normalized_briefs = []
    for brief in briefs:
        if not isinstance(brief, dict):
            raise ValueError("Each scene brief must be an object")
        headline = str(brief.get("headline", "")).strip()
        if len(headline) > 65:
            headline = headline[:65].rstrip()
        supporting = brief.get("supporting_image", "none")
        if supporting not in {"none", "verified-source"}:
            supporting = "none"
        normalized_briefs.append({
            "headline": headline,
            "supporting_image": supporting,
        })
    words = []
    for i, transcript in enumerate(speech["source_transcripts"]):
        words.extend(remap_words(transcript, cuts, i))
    return {**result, "cuts": cuts, "scene_briefs": normalized_briefs,
            "words": sorted(words, key=lambda w: w["start"]),
            "editing_strategy": strategy}
