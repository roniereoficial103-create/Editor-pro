"""Runnable baseline worker. Editorial motions and AI agents are not yet integrated."""
import argparse
import asyncio
import json
from pathlib import Path
from media import probe, preview
from assembly import assemble
from finishing import finish
from quality import inspect_render
from timeline import validate_cuts

async def run(args):
    output=Path(args.output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    sources=[str(Path(s).resolve(strict=True)) for s in args.sources]
    durations=[float((await probe(s))["format"]["duration"]) for s in sources]
    if args.timeline:
        cuts=json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    else:
        cuts=[{"source":i,"start":0,"end":d} for i,d in enumerate(durations)]
    cuts=validate_cuts(cuts,durations)
    assembled=await assemble(sources,cuts,output/"assembly.mp4",vertical=not args.horizontal)
    final=await finish(assembled["path"],output/"master.mp4",lut=args.lut,music=args.music)
    review=await inspect_render(final["path"],expected_duration=assembled["duration"],vertical=not args.horizontal)
    await preview(final["path"],output/"preview.mp4")
    result={"master":final["path"],"preview":str(output/"preview.mp4"),"review":review,
            "editorial_review_required":True,"limitations":["No automatic motion graphics","No automatic AI cut selection"]}
    (output/"review.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources",nargs="+")
    parser.add_argument("--output",required=True)
    parser.add_argument("--timeline",help="JSON array of source/start/end cuts")
    parser.add_argument("--lut")
    parser.add_argument("--music")
    parser.add_argument("--horizontal",action="store_true")
    asyncio.run(run(parser.parse_args()))
