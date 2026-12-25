"""Real trial on ONE simulated sentence. The result is not validated."""
import sys

from dotenv import load_dotenv

from agents.llm import LLM, AgentError, QuotaExhausted
from agents.pipeline import analyse, summarise
from tools.csv_loader import load_clips


def main() -> int:
    load_dotenv(".env", encoding="utf-8-sig")
    clip = load_clips("data/sample.csv")[0]
    try:
        llm = LLM.from_env()
        result = analyse(llm, clip.reference_text, clip.hypothesis_text)
        for item in result["items"]:
            print(f"Erreur {item['index']} : {item['category']} / {item['severity']} / {item['correction']}")
        summary = summarise(llm, {
            "sentences": 1, "errors": len(result["items"]), "highest_severity": result["severity"],
        }, simulated=True)
        print("Resume (essai, non valide) :", summary.summary_fr)
    except (AgentError, QuotaExhausted) as exc:
        print(f"ECHEC : {exc}")
        return 1
    usage = llm.usage
    print(f"Appels : {usage.calls}  Tokens : {usage.tokens}  Modeles : {sorted(set(usage.models))}")
    print(f"Duree par appel (s) : {', '.join(f'{s:.1f}' for s in usage.seconds)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
