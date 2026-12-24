"""Usage: python -m evals.run_eval   (exam for agents 1 and 2)."""
import csv
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from agents.llm import LLM, AgentError, KeyRefused, QuotaExhausted
from agents.pipeline import analyse
from orchestration.run import p95

GOLDEN, RESULTS = Path(__file__).parent / "golden.csv", Path("data/output/eval.json")


def load_cases() -> list[dict]:
    with GOLDEN.open(encoding="utf-8-sig", newline="") as handle:
        cases = list(csv.DictReader(handle))
    for case in cases:
        case["expected"] = [pair.split(":") for pair in case["expected"].split("|") if pair]
    return cases


def grade(expected: list, items: list[dict]) -> dict:
    got = [[i["category"], i["severity"]] for i in items]
    same_size = len(got) == len(expected)
    return {
        "status": "passed" if got == expected else "failed",
        "got": got,
        "category_ok": sum(e[0] == g[0] for e, g in zip(expected, got)) if same_size else 0,
        "severity_ok": sum(e[1] == g[1] for e, g in zip(expected, got)) if same_size else 0,
        # Must never happen: a number or negation error rated below critical.
        "critical_missed": any(
            e[0] in ("number", "negation") and (not same_size or got[i][1] != "critical")
            for i, e in enumerate(expected)),
    }


def main() -> int:
    load_dotenv(".env", encoding="utf-8-sig")
    cases, results = load_cases(), {}
    try:
        llm = LLM.from_env()
        for case in cases:
            try:
                answer = analyse(llm, case["reference_text"], case["hypothesis_text"])
                results[case["case_id"]] = grade(case["expected"], answer["items"])
            except (KeyRefused, QuotaExhausted):
                raise
            except AgentError as exc:
                results[case["case_id"]] = {"status": "error", "reason": str(exc)}
    except (AgentError, QuotaExhausted) as exc:
        print(f"ARRET : {exc}")
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=1), encoding="utf-8")
    count = {s: sum(r["status"] == s for r in results.values()) for s in ("passed", "failed", "error")}
    print(f"passed {count['passed']}  failed {count['failed']}  error {count['error']}"
          f"  not run {len(cases) - len(results)}")
    graded = [c for c in cases if results.get(c["case_id"], {}).get("status") in ("passed", "failed")]
    total = sum(len(c["expected"]) for c in graded)
    if total:
        for label in ("category_ok", "severity_ok"):
            good = sum(results[c["case_id"]][label] for c in graded)
            print(f"{label} : {good}/{total}")
    missed = [k for k, r in results.items() if r.get("critical_missed")]
    print(f"Critique manque : {len(missed)} {' '.join(missed)}")
    for name, result in results.items():
        if result["status"] == "failed":
            print(f"  {name} : obtenu {result['got']}")
    if llm_usage := locals().get("llm"):
        print(f"Appels : {llm_usage.usage.calls}  Tokens : {llm_usage.usage.tokens}"
              f"  P95 : {p95(llm_usage.usage.seconds):.1f} s")
    return 0 if count["passed"] == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
