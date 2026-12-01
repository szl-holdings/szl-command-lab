"""Synthetic Boop handoff review surface for the SZL Atlas."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import model, replay

ROOT = Path(__file__).resolve().parent
EXAMPLES = {name: ROOT / "fixtures" / f"{name}.json" for name in ("intact", "gap", "late")}


def review(name: str) -> dict:
    path = EXAMPLES[name]
    raw = path.read_bytes()
    record = json.loads(raw)
    summary = replay.summarize(record)
    probability, model_sha = model.predict_with_identity(record)
    state = summary["first_remote_issue"]["state"]
    return {
        "name": name,
        "record": record,
        "summary": summary,
        "model": {
            "p_supported": probability,
            "threshold": 0.5,
            "agrees_with_replay": (probability >= 0.5) == (state == "supported"),
            "model_sha256": model_sha,
        },
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "event_count": len(record["command_audit"]["events"]),
        "gap_count": len(record["command_audit"]["gaps"]),
    }


def all_reviews() -> list[dict]:
    return [review(name) for name in EXAMPLES]


def page_data() -> str:
    return json.dumps(all_reviews(), separators=(",", ":"), allow_nan=False)
