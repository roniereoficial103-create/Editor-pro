"""Run the complete editing workflow from the command line."""
import argparse
import asyncio
import json
from pathlib import Path

from agents import EditingJob, run
from agent_runtime import build_executors


async def main(args):
    sources = [str(Path(item).expanduser().resolve(strict=True))
               for item in args.sources]
    output = Path(args.output).expanduser().resolve()
    executors = build_executors(
        reference_folder=args.references, output_dir=output,
        lut=args.lut, music=args.music, vertical=not args.horizontal,
        auto_motions=args.enable_motion, captions=not args.no_captions)
    job = EditingJob(sources=sources, instructions=args.instructions,
                     reference_folder=(str(Path(args.references).expanduser().resolve()) if args.references else ""),
                     style=args.style)

    def notify(agent, state):
        print(f"[{state.upper():9}] {agent}", flush=True)

    result = await run(job, executors, notify=notify)
    report = {
        "approved": result["approved"],
        "master": result["preview"]["path"],
        "preview": result["review"]["preview"],
        "review": result["review"]["review"],
        "agent_status": job.status,
        "style": job.style,
        "art_direction": job.outputs["art_direction"],
    }
    (output / "agent-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", help="Source video files")
    parser.add_argument("--references", required=True,
                        help="Local folder containing reference videos")
    parser.add_argument("--output", required=True)
    parser.add_argument("--instructions", default="")
    parser.add_argument("--style", choices=["static"], default="static")
    parser.add_argument("--lut")
    parser.add_argument("--music")
    parser.add_argument("--horizontal", action="store_true")
    parser.add_argument("--enable-motion", action="store_true",
                        help="Explicitly enable motion layers for this job")
    parser.add_argument("--no-captions", action="store_true")
    asyncio.run(main(parser.parse_args()))
