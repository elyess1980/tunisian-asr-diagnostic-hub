"""Usage: python -m scripts.compute_metrics data/sample.csv"""
import csv
import sys
from dataclasses import asdict
from pathlib import Path

from tools.csv_loader import CsvError, load_clips
from tools.metrics import measure, weekly_wer

OUTPUT = Path("data/output/metrics.csv")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage : python -m scripts.compute_metrics <fichier.csv>")
        return 2
    try:
        results = [measure(clip) for clip in load_clips(argv[0])]
    except CsvError as exc:
        print("REFUSE")
        for error in exc.errors:
            print(f"  - {error}")
        return 1
    except ValueError as exc:
        print(f"REFUSE : {exc}")
        return 1
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(asdict(results[0])))
        writer.writeheader()
        writer.writerows(asdict(item) for item in results)
    for item in results:
        alert = "  NOMBRE DIFFERENT" if item.number_mismatch else ""
        print(f"{item.clip_id}  WER brut {item.wer_raw:.0%}  corrige {item.wer:.0%}  CER {item.cer:.0%}{alert}")
    for week, (raw, corrected) in weekly_wer(results).items():
        print(f"Semaine {week} : WER brut {raw:.1%}  corrige {corrected:.1%}")
    print(f"Fichier cree : {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
