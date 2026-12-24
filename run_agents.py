"""Run the complete editing workflow from the command line."""
import argparse
import asyncio
import json
from pathlib import Path

from agents import EditingJob, run, AGENTS
from agent_runtime import build_executors


async def main(args):
    sources = [str(Path(item).expanduser().resolve(strict=True))
               for item in args.sources]
    output = Path(args.output).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    progress_path = Path(args.progress).expanduser().resolve() if args.progress else None
    executors = build_executors(
        reference_folder=args.references, output_dir=output,
        lut=args.lut, music=args.music, vertical=not args.horizontal,
        auto_motions=args.enable_motion, captions=not args.no_captions)
    job = EditingJob(sources=sources, instructions=args.instructions,
                     reference_folder=(str(Path(args.references).expanduser().resolve()) if args.references else ""),
                     style=args.style)

    def notify(agent, state):
        print(f"[{state.upper():9}] {agent}", flush=True)
        if progress_path:
            completed = sum(value == "completed" for value in job.status.values())
            snapshot = {
                "status": "running", "message": f"Etapa: {agent} ({state})",
                "agents": job.status, "completed": completed,
                "total": len(AGENTS), "percent": round(completed * 100 / len(AGENTS)),
            }
            progress_path.parent.mkdir(parents=True, exist_ok=True)
            progress_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2),
                                     encoding="utf-8")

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
    if progress_path:
        completed = sum(value == "completed" for value in job.status.values())
        progress_path.write_text(json.dumps({
            "status": "completed", "message": "Edição concluída",
            "agents": job.status, "completed": completed,
            "total": len(AGENTS), "percent": 100,
            "output": str(output), "preview": report["preview"], "master": report["master"],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", help="Source video files")
    parser.add_argument("--references", help="Optional folder containing reference videos")
    parser.add_argument("--output", required=True)
    parser.add_argument("--progress", help="Optional JSON progress file for the local Studio")
    parser.add_argument("--instructions", default="")
    parser.add_argument("--style", choices=["static"], default="static")
    parser.add_argument("--lut")
    parser.add_argument("--music")
    parser.add_argument("--horizontal", action="store_true")
    parser.add_argument("--enable-motion", action="store_true",
                        help="Explicitly enable motion layers for this job")
    parser.add_argument("--no-captions", action="store_true")
    asyncio.run(main(parser.parse_args()))
