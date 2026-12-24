"""Rules A to E: writings that are NOT counted as errors."""
import json
import re
import unicodedata
from pathlib import Path

_DATA = json.loads((Path(__file__).parent.parent / "data" / "equivalences.json").read_text(encoding="utf-8"))
_INSTITUTIONS = {form: name for name, forms in _DATA["institutions"].items() for form in forms}
_NUMBERS = {word: str(value) for word, value in _DATA["numbers"].items()}
_HAMZA = str.maketrans({"أ": "ا", "إ": "ا"})  # rule E
_DECIMAL = re.compile(r"(?<=\d)[.,](?=\d)")


def _strip_punctuation(text: str) -> str:
    """Rule D. Keeps % and the separator inside a decimal number."""
    keep = {m.start() for m in _DECIMAL.finditer(text)}
    return "".join(
        " " if unicodedata.category(char).startswith("P") and char != "%" and i not in keep else char
        for i, char in enumerate(text)
    )


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold().translate(_HAMZA)
    # Arabic-Indic digits become 0-9.
    text = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)
    words: list[str] = []
    for word in _strip_punctuation(text).split():
        word = _INSTITUTIONS.get(word, word)  # rule A
        if word in ("sonede", "steg") and words and words[-1] in ("ال", "الـ"):
            words.pop()
        if word.startswith("ال") and word[2:] in _NUMBERS:  # "العشرة" is 10 too
            word = word[2:]
        word = _NUMBERS.get(word, word)  # rule B
        if len(word) >= 5 and word.startswith("ما") and word.endswith("ش"):
            words += ["ما", word[2:]]  # rule C
        else:
            words.append(word)
    return " ".join(words)
