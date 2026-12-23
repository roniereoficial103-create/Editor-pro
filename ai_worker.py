"""AI-directed editing worker with optional supplied motion assets."""
import argparse
import asyncio
import json
from pathlib import Path
from reference_analysis import analyze_folder
from speech_edit import plan_speech
from director import direct
from assembly import assemble
from finishing import finish
from caption_render import render_captions
from motion_layers import composite
from motion_generator import generate
from ai_provider import plan
from quality import inspect_render
from media import preview

async def run(args):
    out=Path(args.output).resolve()
    out.mkdir(parents=True,exist_ok=True)
    sources=[str(Path(s).resolve(strict=True)) for s in args.sources]
    references=await analyze_folder(args.references)
    speech=await plan_speech(sources)
    direction=await direct(sources,speech,references,args.instructions)
    (out/"direction.json").write_text(json.dumps(direction,ensure_ascii=False,indent=2),encoding="utf-8")
    assembled=await assemble(sources,direction["cuts"],out/"assembly.mp4")
    final=await finish(assembled["path"],out/"finished.mp4",lut=args.lut,music=args.music)
    if args.auto_motions and args.motions:
        raise ValueError("Choose automatic or supplied motions")
    if args.auto_motions:
        briefs=await plan("Return JSON object with layers array. Each layer has start, end (seconds on edited timeline, 1-30 seconds duration), title (max 65 characters), subtitle (max 100), accent (hex color). Use sparse typography only; do not invent claims.",{"direction":direction,"duration":assembled["duration"]})
        layers=await generate(briefs["layers"],out/"motion-assets",assembled["duration"])
        if layers:
            final=await composite(final["path"],out/"auto-motions.mp4",layers)
    if args.motions:
        final=await composite(final["path"],out/"motions.mp4",json.loads(Path(args.motions).read_text()))
    if args.captions:
        final=await render_captions(final["path"],out/"captioned.mp4",direction["words"])
    review=await inspect_render(final["path"],expected_duration=assembled["duration"])
    await preview(final["path"],out/"preview.mp4")
    result={"master":final["path"],"preview":str(out/"preview.mp4"),"review":review,
            "approved":False,"limitations":["Automatic motions limited to typography template","Human editorial approval required"]}
    (out/"review.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources",nargs="+")
    p.add_argument("--references",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--instructions",default="")
    p.add_argument("--lut")
    p.add_argument("--music")
    p.add_argument("--motions")
    p.add_argument("--auto-motions",action="store_true")
    p.add_argument("--captions",action="store_true")
    print(json.dumps(asyncio.run(run(p.parse_args())),ensure_ascii=False,indent=2))
