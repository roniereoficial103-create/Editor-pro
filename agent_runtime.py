"""Concrete executors connecting the agent graph to the media pipeline."""
from pathlib import Path

from agents import AGENTS
from assembly import assemble
from caption_render import render_captions
from director import direct
from finishing import finish
from media import preview
from motion_generator import generate
from motion_layers import composite
from quality import inspect_render
from reference_analysis import analyze_folder
from speech_edit import plan_speech
from static_art_direction import build_art_direction
from agent_knowledge import get_agent_policy, assert_motion_permission


def build_executors(*, reference_folder=None, output_dir, lut=None, music=None,
                    vertical=True, auto_motions=False, captions=True):
    references_path = (
        Path(reference_folder).expanduser().resolve(strict=True)
        if reference_folder else None
    )
    output = Path(output_dir).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    lut_path = str(Path(lut).expanduser().resolve(strict=True)) if lut else None
    music_path = str(Path(music).expanduser().resolve(strict=True)) if music else None

    async def references(ctx):
        return await analyze_folder(references_path)

    async def director(ctx):
        speech = await plan_speech(ctx["sources"])
        direction = await direct(
            ctx["sources"], speech, ctx["dependencies"]["references"],
            ctx["instructions"], style=ctx["style"],
            motion_requested=auto_motions)
        return {"speech": speech, "direction": direction}

    async def art_direction(ctx):
        direction = ctx["dependencies"]["director"]["direction"]
        result = build_art_direction(direction, style=ctx["style"])
        result["knowledge_policy"] = get_agent_policy()
        result["knowledge_sources"] = ["manual-mestre", "kit-edicao"]
        return result

    async def cuts(ctx):
        planned = ctx["dependencies"]["director"]
        art = ctx["dependencies"]["art_direction"]
        return {
            "cuts": planned["direction"]["cuts"],
            "words": planned["direction"]["words"],
            "duration": sum(c["end"] - c["start"] for c in planned["direction"]["cuts"]),
            "art_direction": art,
            "editing_strategy": planned["direction"]["editing_strategy"],
        }

    async def color(ctx):
        return {"lut": lut_path, "vertical": vertical}

    async def motion(ctx):
        strategy = ctx["dependencies"]["cuts"]["editing_strategy"]
        permitted = (
            strategy["motion_policy"]["enabled"]
            and assert_motion_permission(explicitly_enabled=auto_motions)
        )
        if not permitted:
            return {"layers": [], "disabled_by_style_default": True}
        direction = ctx["dependencies"]["director"]["direction"]
        duration = ctx["dependencies"]["cuts"]["duration"]
        from ai_provider import plan as ask_ai
        brief_result = await ask_ai(
            "Return JSON object with a layers array. Each layer has start and end "
            "seconds on the edited timeline, title (max 65 chars), subtitle "
            "(max 100 chars), and accent (hex). Keep typography sparse and readable. "
            "Do not invent claims, names, numbers or visual assets.",
            {"direction": direction, "duration": duration,
             "editing_strategy": strategy})
        layers = await generate(brief_result.get("layers", []),
                                output / "motion-assets", duration)
        return {"layers": layers}

    async def sound(ctx):
        return {"music": music_path, "music_gain": 0.10}

    async def captions_agent(ctx):
        return {"words": ctx["dependencies"]["cuts"]["words"], "enabled": captions}

    async def assembly_agent(ctx):
        cut_plan = ctx["dependencies"]["cuts"]
        color_plan = ctx["dependencies"]["color"]
        sound_plan = ctx["dependencies"]["sound"]
        motion_plan = ctx["dependencies"]["motion"]
        caption_plan = ctx["dependencies"]["captions"]
        assembled = await assemble(
            ctx["sources"], cut_plan["cuts"], output / "assembly.mp4",
            vertical=color_plan["vertical"], art_direction=cut_plan["art_direction"])
        rendered = await finish(
            assembled["path"], output / "finished.mp4",
            lut=color_plan["lut"], music=sound_plan["music"],
            music_gain=sound_plan["music_gain"])
        current = rendered["path"]
        if motion_plan["layers"]:
            result = await composite(current, output / "motions.mp4",
                                     motion_plan["layers"])
            current = result["path"]
        if caption_plan["enabled"] and caption_plan["words"]:
            result = await render_captions(current, output / "master.mp4",
                                           caption_plan["words"])
            current = result["path"]
        else:
            import shutil
            destination = output / "master.mp4"
            if Path(current) != destination:
                shutil.copyfile(current, destination)
            current = str(destination)
        return {
            "path": current, "duration": assembled["duration"],
            "cuts": assembled["cuts"], "art_direction": cut_plan["art_direction"],
            "static_graphics_rendered": assembled.get("static_graphics_rendered", False),
        }

    async def quality_agent(ctx):
        rendered = ctx["dependencies"]["assembly"]
        review = await inspect_render(
            rendered["path"], expected_duration=rendered["duration"], vertical=vertical)
        preview_path = output / "preview.mp4"
        await preview(rendered["path"], preview_path)
        return {
            "approved": False, "technical_pass": review["technical_pass"],
            "review": review, "master": rendered["path"],
            "preview": str(preview_path),
            "note": "Aprovação editorial humana ainda é necessária.",
        }

    executors = {
        "references": references, "director": director, "art_direction": art_direction,
        "cuts": cuts, "color": color, "motion": motion, "sound": sound,
        "captions": captions_agent, "assembly": assembly_agent, "quality": quality_agent,
    }
    if set(executors) != set(AGENTS):
        raise RuntimeError("Executor map does not match the agent graph")
    return executors
