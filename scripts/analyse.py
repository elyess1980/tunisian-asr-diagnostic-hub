"""Usage: python -m scripts.analyse data/sample.csv"""
import sys

from dotenv import load_dotenv

from agents.llm import LLM, AgentError
from agents.pipeline import analyse
from orchestration.review import ReviewError, write_review
from orchestration.run import p95, run
from scripts.paths import workspace
from tools.csv_loader import CsvError, load_clips


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage : python -m scripts.analyse <fichier.csv>")
        return 2
    load_dotenv(".env", encoding="utf-8-sig")
    try:
        paths = workspace(argv[0])
        clips = load_clips(argv[0])
        llm = LLM.from_env()
        state, stopped = run(clips, lambda ref, hyp: analyse(llm, ref, hyp), paths.state)
        lines = write_review(paths.review, clips, state)
    except CsvError as exc:
        print("REFUSE :", "; ".join(exc.errors))
        return 1
    except (AgentError, ReviewError, ValueError) as exc:
        print(f"ECHEC : {exc}")
        return 1
    failed = [c.clip_id for c in clips if state.get(c.clip_id, {}).get("status") == "error"]
    done = sum(state.get(c.clip_id, {}).get("status") == "done" for c in clips)
    print(f"Analysees : {done}/{len(clips)}  En erreur : {len(failed)} {' '.join(failed)}")
    print(f"Appels : {llm.usage.calls}  Tokens : {llm.usage.tokens}  P95 : {p95(llm.usage.seconds):.1f} s")
    print(f"A verifier : {lines} erreurs dans {paths.review}")
    if stopped:
        print("LIMITE GROQ : relancez la meme commande plus tard, le travail est garde.")
    return 1 if stopped or failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
