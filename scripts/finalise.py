"""Usage: python -m scripts.finalise data/sample.csv  (after your review)."""
import csv
import sys
from pathlib import Path

from dotenv import load_dotenv

from agents.llm import LLM, AgentError, QuotaExhausted
from agents.pipeline import summarise
from orchestration.review import FIELDS, ReviewError, approved, audit, read_review
from orchestration.run import load_state
from scripts.analyse import REVIEW, STATE
from tools.csv_loader import CsvError, load_clips

FINAL, SUMMARY = Path("data/output/final.csv"), Path("data/output/summary.md")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage : python -m scripts.finalise <fichier.csv>")
        return 2
    load_dotenv(".env", encoding="utf-8-sig")
    try:
        clips = load_clips(argv[0])
        state = load_state(STATE)
        rows = read_review(REVIEW)
        final, figures = approved(clips, state, rows)
        FINAL.parent.mkdir(parents=True, exist_ok=True)
        with FINAL.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter=";")
            writer.writeheader()
            writer.writerows(final)
        logged = audit(Path("data/output/audit.log"), rows)
        print(f"Approuvees : {figures['approved_errors']}  En attente : {figures['errors_waiting_for_review']}"
              f"  Nouvelles decisions notees : {logged}")
        SUMMARY.unlink(missing_ok=True)  # never leave an outdated summary
        if not final:
            print("Aucune erreur approuvee : pas de resume.")
            return 0
        text = summarise(LLM.from_env(), figures)
        SUMMARY.write_text(f"# Résumé\n\n{text.summary_fr}\n\n# Summary\n\n{text.summary_en}\n", encoding="utf-8")
        print(f"Resume cree : {SUMMARY}")
    except CsvError as exc:
        print("REFUSE :", "; ".join(exc.errors))
        return 1
    except PermissionError:
        print("ECHEC : fermez les fichiers ouverts puis recommencez")
        return 1
    except (AgentError, QuotaExhausted, ReviewError) as exc:
        print(f"ECHEC : {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
