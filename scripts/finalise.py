"""Usage: python -m scripts.finalise data/sample.csv  (after your review)."""
import csv
import sys

from dotenv import load_dotenv

from agents.llm import LLM, AgentError, QuotaExhausted
from agents.pipeline import summarise
from orchestration.review import FIELDS, ReviewError, approved, audit, read_review
from orchestration.run import load_state
from scripts.paths import workspace
from tools.csv_loader import CsvError, load_clips


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage : python -m scripts.finalise <fichier.csv>")
        return 2
    load_dotenv(".env", encoding="utf-8-sig")
    try:
        paths = workspace(argv[0])
        clips = load_clips(argv[0])
        state = load_state(paths.state)
        rows = read_review(paths.review)
        final, figures = approved(clips, state, rows)
        paths.final.parent.mkdir(parents=True, exist_ok=True)
        with paths.final.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter=";")
            writer.writeheader()
            writer.writerows(final)
        logged = audit(paths.audit, rows)
        print(f"Approuvees : {figures['approved_errors']}  En attente : {figures['errors_waiting_for_review']}"
              f"  Nouvelles decisions notees : {logged}")
        paths.summary.unlink(missing_ok=True)  # never leave an outdated summary
        if not final:
            print("Aucune erreur approuvee : pas de resume.")
            return 0
        text = summarise(LLM.from_env(), figures, simulated=not paths.private)
        paths.summary.write_text(f"# Résumé\n\n{text.summary_fr}\n\n# Summary\n\n{text.summary_en}\n", encoding="utf-8")
        print(f"Resume cree : {paths.summary}")
    except CsvError as exc:
        print("REFUSE :", "; ".join(exc.errors))
        return 1
    except PermissionError:
        print("ECHEC : fermez les fichiers ouverts puis recommencez")
        return 1
    except (AgentError, QuotaExhausted, ReviewError, ValueError) as exc:
        print(f"ECHEC : {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
