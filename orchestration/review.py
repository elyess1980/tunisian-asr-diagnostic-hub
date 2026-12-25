"""The review file is where the human decides (rule 8)."""
import csv
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from orchestration.run import fingerprint
from tools.metrics import measure
from tools.schemas import Clip

SEVERITY_FR = {"critical": "critique", "important": "important", "medium": "moyen", "minor": "mineur"}
FIELDS = ["clip_id", "index", "empreinte", "phrase_reference", "phrase_modele", "mot_reference",
          "mot_modele", "categorie", "gravite", "correction", "decision", "gravite_corrigee"]
SEVERITY_EN = {french: english for english, french in SEVERITY_FR.items()}
DECISIONS = {"", "oui", "non"}


class ReviewError(Exception):
    pass


def _safe(text: str) -> str:
    """Stop a spreadsheet from running a cell as a formula."""
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


def read_review(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            first = handle.readline()
            handle.seek(0)
            rows = list(csv.DictReader(handle, delimiter=";" if ";" in first else ","))
    except UnicodeDecodeError:
        raise ReviewError("revue.csv n'est plus en UTF-8 : enregistrez en 'CSV UTF-8'") from None
    if rows and any(name not in rows[0] for name in FIELDS):
        raise ReviewError("revue.csv : une colonne a disparu")
    for number, row in enumerate(rows, start=2):
        row["decision"] = (row["decision"] or "").strip().lower()
        row["gravite_corrigee"] = (row["gravite_corrigee"] or "").strip().lower()
        if row["decision"] not in DECISIONS:
            raise ReviewError(f"ligne {number} : decision = oui, non ou vide")
        if row["gravite_corrigee"] not in {"", *SEVERITY_FR.values()}:
            raise ReviewError(f"ligne {number} : gravite_corrigee = critique, important, moyen, mineur ou vide")
    return rows


def write_review(path: Path, clips: list[Clip], state: dict) -> int:
    """Rewrite the file, keeping earlier decisions for unchanged sentences."""
    earlier = {(r["clip_id"], str(r["index"]), r["empreinte"]): r for r in read_review(path)}
    rows = []
    for clip in clips:
        entry = state.get(clip.clip_id)
        if not entry or entry["status"] != "done":
            continue
        for item in entry["items"]:
            old = earlier.get((clip.clip_id, str(item["index"]), entry["fingerprint"]), {})
            rows.append({
                "clip_id": clip.clip_id, "index": item["index"], "empreinte": entry["fingerprint"],
                "phrase_reference": _safe(clip.reference_text), "phrase_modele": _safe(clip.hypothesis_text),
                "mot_reference": _safe(item["reference"]), "mot_modele": _safe(item["hypothesis"]),
                "categorie": item["category"], "gravite": SEVERITY_FR[item["severity"]],
                "correction": item["correction"], "decision": old.get("decision", ""),
                "gravite_corrigee": old.get("gravite_corrigee", ""),
            })
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter=";")
            writer.writeheader()
            writer.writerows(rows)
    except PermissionError:
        raise ReviewError("fermez revue.csv puis recommencez") from None
    return len(rows)


def approved(clips: list[Clip], state: dict, rows: list[dict]) -> tuple[list[dict], dict]:
    """Keep only 'oui'. Rows that no longer match the sentences are ignored."""
    marks = {clip.clip_id: fingerprint(clip) for clip in clips}
    current = {(c, str(i["index"]), e["fingerprint"]) for c, e in state.items()
               if e["status"] == "done" and marks.get(c) == e["fingerprint"] for i in e["items"]}
    rows = [r for r in rows if (r["clip_id"], str(r["index"]), r["empreinte"]) in current]
    decided = {(r["clip_id"], str(r["index"])) for r in rows if r["decision"]}
    final = [{**r, "gravite": r["gravite_corrigee"] or r["gravite"]} for r in rows if r["decision"] == "oui"]
    complete = [
        clip for clip in clips
        if (entry := state.get(clip.clip_id)) and entry["status"] == "done"
        and entry["fingerprint"] == fingerprint(clip)
        and all((clip.clip_id, str(i["index"])) in decided for i in entry["items"])
    ]
    results = [measure(clip) for clip in complete]
    words = sum(r.words for r in results)
    figures = {
        "sentences_total": len(clips),
        "sentences_fully_reviewed": len(complete),
        "approved_errors": len(final),
        "errors_waiting_for_review": sum(1 for r in rows if not r["decision"]),
        "approved_by_severity": dict(Counter(SEVERITY_EN[r["gravite"]] for r in final)),
        "approved_by_category": dict(Counter(r["categorie"] for r in final)),
        "word_error_rate_percent_reviewed_sentences": round(100 * sum(r.errors for r in results) / words, 1) if words else None,
    }
    return final, figures


def audit(path: Path, rows: list[dict]) -> int:
    """Append each new decision once. No sentence text in the log."""
    path.parent.mkdir(parents=True, exist_ok=True)
    known = set()
    if path.exists():
        known = {line.split(" ", 1)[1] for line in path.read_text(encoding="utf-8").splitlines() if " " in line}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    new = []
    for r in rows:
        if r["decision"]:
            line = (f"{r['clip_id']} {r['index']} {r['empreinte']} decision={r['decision']} "
                    f"gravite={r['gravite_corrigee'] or r['gravite']}")
            if line not in known:
                new.append(f"{now} {line}\n")
    with path.open("a", encoding="utf-8") as handle:
        handle.writelines(new)
    return len(new)
