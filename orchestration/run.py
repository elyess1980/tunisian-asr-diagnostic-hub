"""Analyse every sentence, saving after each one so a stopped run can resume."""
import hashlib
import json
import math
import os
from pathlib import Path

from agents.llm import AgentError, KeyRefused, QuotaExhausted
from tools.schemas import Clip


def fingerprint(clip: Clip) -> str:
    text = f"{clip.reference_text}\x00{clip.hypothesis_text}"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def load_state(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(temporary, path)  # never leaves a half-written file


def run(clips: list[Clip], analyse, path: Path) -> tuple[dict, bool]:
    """Returns (state, stopped_by_quota). `analyse(reference, hypothesis)`."""
    state = load_state(path)
    for clip in clips:
        previous = state.get(clip.clip_id)
        mark = fingerprint(clip)
        if previous and previous["status"] == "done" and previous["fingerprint"] == mark:
            continue
        try:
            result = analyse(clip.reference_text, clip.hypothesis_text)
        except KeyRefused:
            raise
        except QuotaExhausted:
            return state, True
        except AgentError as exc:
            state[clip.clip_id] = {"status": "error", "fingerprint": mark, "reason": str(exc)}
        else:
            state[clip.clip_id] = {"status": "done", "fingerprint": mark, **result}
        save_state(path, state)
    return state, False


def p95(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[math.ceil(0.95 * len(ordered)) - 1] if ordered else 0.0
