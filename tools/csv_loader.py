"""Read and check the input CSV. Error messages never include sentence text."""
import csv
from pathlib import Path

from pydantic import ValidationError

from tools.schemas import COLUMNS, Clip


class CsvError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


def load_clips(path: str | Path) -> list[Clip]:
    try:
        # utf-8-sig also accepts the BOM that Excel adds.
        with open(path, encoding="utf-8-sig", newline="") as handle:
            return _read(csv.DictReader(handle, strict=True))
    except FileNotFoundError:
        raise CsvError(["fichier introuvable"]) from None
    except UnicodeDecodeError:
        raise CsvError(["le fichier n'est pas en UTF-8"]) from None
    except (OSError, csv.Error):
        raise CsvError(["fichier illisible ou CSV mal forme"]) from None


def _read(reader: csv.DictReader) -> list[Clip]:
    header = reader.fieldnames or []
    missing = [name for name in COLUMNS if name not in header]
    if missing:
        raise CsvError([f"colonne manquante : {name}" for name in missing])
    if len(header) != len(set(header)):
        raise CsvError(["une colonne apparait deux fois"])

    clips: list[Clip] = []
    errors: list[str] = []
    seen: set[str] = set()
    for row in reader:
        line = reader.line_num
        if None in row or None in row.values():
            errors.append(f"ligne {line} : nombre de valeurs incorrect")
            continue
        try:
            clip = Clip(**{name: row[name] for name in COLUMNS})
        except ValidationError as exc:
            for problem in exc.errors():
                reason = problem["msg"].removeprefix("Value error, ")
                errors.append(f"ligne {line}, {problem['loc'][0]} : {reason}")
            continue
        if clip.clip_id in seen:
            errors.append(f"ligne {line} : clip_id en double")
            continue
        seen.add(clip.clip_id)
        clips.append(clip)

    if not clips and not errors:
        errors.append("le fichier ne contient aucune ligne")
    if errors:
        raise CsvError(errors)
    return clips
