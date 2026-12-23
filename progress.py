"""Atomic progress snapshots for a local worker and dashboard."""
import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timezone
from agents import AGENTS

class Progress:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.states = dict.fromkeys(AGENTS, "pending")
        self.write()

    def __call__(self, agent, status):
        if agent not in self.states or status not in {"pending","running","completed","failed"}:
            raise ValueError("Invalid agent event")
        self.states[agent] = status
        self.write()

    def write(self):
        completed = sum(s == "completed" for s in self.states.values())
        data = {
            "agents": self.states,
            "completed": completed,
            "total": len(self.states),
            "percent": round(100 * completed / len(self.states)),
            "status": "failed" if "failed" in self.states.values() else
                      "stages_completed" if completed == len(self.states) else "processing",
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        fd, tmp = tempfile.mkstemp(dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
