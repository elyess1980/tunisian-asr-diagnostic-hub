"""Usage: python -m scripts.validate_csv data/sample.csv"""
import sys

from tools.csv_loader import CsvError, load_clips


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage : python -m scripts.validate_csv <fichier.csv>")
        return 2
    try:
        clips = load_clips(argv[0])
    except CsvError as exc:
        print("REFUSE")
        for error in exc.errors:
            print(f"  - {error}")
        return 1
    print(f"ACCEPTE : {len(clips)} lignes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
