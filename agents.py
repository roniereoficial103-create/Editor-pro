"""Editor Pro: asynchronous agent orchestration with real executor adapters."""
import asyncio
from dataclasses import dataclass, field
from typing import Awaitable, Callable, Any

REFERENCE_FOLDER = "1sLyTtTrxvLnDaTWQiQJOX0tTAD0robgE"
AGENTS = {
    "references": ("Analyze reference footage and derive style", ()),
    "director": ("Plan narrative and editing", ("references",)),
    "cuts": ("Select stable takes and preserve speech", ("director",)),
    "color": ("Normalize log footage and grade naturally", ("cuts",)),
    "motion": ("Design layered motion graphics", ("cuts",)),
    "sound": ("Clean speech and mix music and effects", ("cuts",)),
    "captions": ("Transcribe and animate readable captions", ("cuts",)),
    "assembly": ("Render synchronized layers", ("color","motion","sound","captions")),
    "quality": ("Inspect rendered preview and return approval or defects", ("assembly",)),
}
Executor = Callable[[dict], Awaitable[dict]]

@dataclass
class EditingJob:
    sources: list[str]
    instructions: str = ""
    reference_folder: str = REFERENCE_FOLDER
    outputs: dict = field(default_factory=dict)
    status: dict = field(default_factory=dict)

async def run(job: EditingJob, executors: dict[str, Executor], notify=lambda *_: None):
    missing = set(AGENTS) - set(executors)
    if missing:
        raise RuntimeError("Missing real executors: " + ", ".join(sorted(missing)))
    if not job.sources:
        raise ValueError("No source footage")
    job.outputs.clear()
    job.status = dict.fromkeys(AGENTS, "pending")
    async def execute(name):
        goal, deps = AGENTS[name]
        job.status[name] = "running"
        notify(name, "running")
        try:
            result = await executors[name]({
                "goal": goal, "sources": job.sources,
                "instructions": job.instructions,
                "reference_folder": job.reference_folder,
                "dependencies": {d: job.outputs[d] for d in deps},
                "export": {"height": 2160, "fps": 30},
            })
            if not isinstance(result, dict) or not result:
                raise ValueError("Executor returned no result")
            job.outputs[name] = result
            job.status[name] = "completed"
            notify(name, "completed")
        except Exception:
            job.status[name] = "failed"
            notify(name, "failed")
            raise
    while len(job.outputs) < len(AGENTS):
        ready = [n for n, (_, deps) in AGENTS.items()
                 if job.status[n] == "pending" and all(d in job.outputs for d in deps)]
        if not ready:
            raise RuntimeError("Unresolved agent dependencies")
        results = await asyncio.gather(*(execute(n) for n in ready), return_exceptions=True)
        for result in results:
            if isinstance(result, BaseException):
                raise result
    return {"approved": job.outputs["quality"].get("approved") is True,
            "preview": job.outputs["assembly"], "review": job.outputs["quality"]}
