"""Usage: python -m scripts.export_powerbi data/history.csv  (after your review)."""
import csv
import sys
from pathlib import Path

from orchestration.review import ReviewError, approved, read_review
from orchestration.run import fingerprint, load_state
from scripts.paths import workspace
from tools.csv_loader import CsvError, load_clips
from tools.metrics import measure, weekly_wer

CATEGORIES = {"number": "Number", "negation": "Negation", "name": "Name", "french": "French word",
              "spelling": "Spelling", "local": "Local word", "other": "Other"}
SEVERITIES = {"critique": ("Critical", 1), "important": ("Important", 2),
              "moyen": ("Medium", 3), "mineur": ("Minor", 4)}


def build(clips, state, rows) -> dict[str, list[dict]]:
    """Star schema. Only approved errors and fully reviewed sentences (rule 8)."""
    final, _ = approved(clips, state, rows)
    decided = {(r["clip_id"], str(r["index"]), r["empreinte"]) for r in rows if r["decision"]}
    reviewed = [
        clip for clip in clips
        if (entry := state.get(clip.clip_id)) and entry["status"] == "done"
        and entry["fingerprint"] == fingerprint(clip)
        and all((clip.clip_id, str(i["index"]), entry["fingerprint"]) in decided for i in entry["items"])
    ]
    results = [measure(clip) for clip in reviewed]
    week_of = {clip.clip_id: clip.period_week for clip in clips}
    return {
        "fact_errors": [{
            "clip_id": r["clip_id"], "week": week_of[r["clip_id"]],
            "category": CATEGORIES[r["categorie"]], "severity": SEVERITIES[r["gravite"]][0],
            "correction": r["correction"],
        } for r in final],
        "fact_clips": [{
            "clip_id": m.clip_id, "week": m.period_week, "words": m.words, "errors": m.errors,
            "words_raw": m.words_raw, "errors_raw": m.errors_raw, "cer": round(m.cer, 4),
            "number_mismatch": int(m.number_mismatch),
        } for m in results],
        "dim_week": [{"week": week} for week in sorted({c.period_week for c in clips})],
        "dim_category": [{"category": name} for name in CATEGORIES.values()],
        "dim_severity": [{"severity": name, "rank": rank} for name, rank in SEVERITIES.values()],
    }


HEADERS = {
    "fact_errors": ["clip_id", "week", "category", "severity", "correction"],
    "fact_clips": ["clip_id", "week", "words", "errors", "words_raw", "errors_raw", "cer", "number_mismatch"],
    "dim_week": ["week"], "dim_category": ["category"], "dim_severity": ["severity", "rank"],
}


def write(tables, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=HEADERS[name])
            writer.writeheader()
            writer.writerows(rows)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage : python -m scripts.export_powerbi <fichier.csv>")
        return 2
    try:
        paths = workspace(argv[0])
        clips = load_clips(argv[0])
        state, rows = load_state(paths.state), read_review(paths.review)
        tables = build(clips, state, rows)
        write(tables, paths.powerbi)
    except CsvError as exc:
        print("REFUSE :", "; ".join(exc.errors))
        return 1
    except (ReviewError, ValueError) as exc:
        print(f"ECHEC : {exc}")
        return 1
    except PermissionError:
        print("ECHEC : fermez Power BI ou Excel puis recommencez")
        return 1
    reviewed = {row["clip_id"] for row in tables["fact_clips"]}
    print(f"Phrases revues : {len(reviewed)}/{len(clips)}  Erreurs approuvees : {len(tables['fact_errors'])}")
    for week, (raw, corrected) in weekly_wer([measure(c) for c in clips if c.clip_id in reviewed]).items():
        print(f"{week} : WER {corrected:.1%} (brut {raw:.1%})")
    print(f"Tables creees dans {paths.powerbi}")
    if paths.private:
        print("Donnees privees : n'enregistrez jamais ces donnees dans powerbi\\asr_dashboard.pbix")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
