"""Agents 1, 2 and 3. No tools, no autonomy. Python has the last word on limits."""
import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from agents.differences import find_differences
from agents.llm import LLM
from tools.normalize import normalize

PROMPTS = Path(__file__).parent.parent / "prompts" / "library"
# Known cities and institutions: Python decides they are names, not the model.
NAMES = set(json.loads((Path(__file__).parent.parent / "data" / "names.json").read_text(encoding="utf-8")))
PREFIXES = ("", "ال", "ل", "ب", "و", "لل")
Category = Literal["number", "negation", "name", "french", "spelling", "local", "other"]
Severity = Literal["minor", "medium", "important", "critical"]
Correction = Literal["dictionary", "training_data", "writing_rule"]
ORDER = ["minor", "medium", "important", "critical"]
# Lowest and highest severity allowed per category (business rules 1 to 6).
LIMITS = {
    "number": ("critical", "critical"), "negation": ("critical", "critical"),
    "name": ("important", "important"), "french": ("minor", "medium"),
    "spelling": ("minor", "medium"), "local": ("medium", "important"),
    "other": ("medium", "medium"),
}


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Label(Strict):
    index: int
    category: Category


class Labels(Strict):
    items: list[Label]


class Rating(Strict):
    index: int
    severity: Severity
    correction: Correction


class Ratings(Strict):
    items: list[Rating]


class Summary(Strict):
    summary_fr: str
    summary_en: str


def _prompt(name: str) -> str:
    return (PROMPTS / f"{name}.txt").read_text(encoding="utf-8")


def _one_per(differences):
    wanted = [d["index"] for d in differences]

    def check(answer):
        if sorted(item.index for item in answer.items) != wanted:
            raise ValueError("un element par difference attendu")

    return check


def _forced_category(difference: dict, reference: str, hypothesis: str) -> str | None:
    pair = (difference["reference"], difference["hypothesis"])
    if any(re.search(r"\d", word) for word in pair):
        return "number"
    words = normalize(reference).split() + normalize(hypothesis).split()
    if "ما" in pair and any(word.endswith("ش") for word in words):
        return "negation"
    word = difference["reference"]
    if any(word.startswith(p) and word[len(p):] in NAMES for p in PREFIXES):
        return "name"
    return None


def clamp(category: str, severity: str) -> str:
    low, high = (ORDER.index(level) for level in LIMITS[category])
    return ORDER[min(max(ORDER.index(severity), low), high)]


def analyse(llm: LLM, reference: str, hypothesis: str) -> dict:
    differences = find_differences(reference, hypothesis)
    if not differences:
        return {"items": [], "severity": None}  # no error: no call
    payload = {"reference": reference, "hypothesis": hypothesis, "differences": differences}
    labels = llm.ask(_prompt("classify_v2"), payload, Labels, _one_per(differences))
    categories = {item.index: item.category for item in labels.items}
    for difference in differences:
        forced = _forced_category(difference, reference, hypothesis)
        if forced:
            categories[difference["index"]] = forced
    payload["differences"] = [{**d, "category": categories[d["index"]]} for d in differences]
    ratings = llm.ask(_prompt("severity_v1"), payload, Ratings, _one_per(differences))
    rated = {item.index: item for item in ratings.items}
    items = [
        {**d, "severity": clamp(d["category"], rated[d["index"]].severity),
         "correction": rated[d["index"]].correction}
        for d in payload["differences"]
    ]
    worst = max((item["severity"] for item in items), key=ORDER.index)  # rule 7
    return {"items": items, "severity": worst}


def _figures(value) -> set[str]:
    return {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", str(value))}


def summarise(llm: LLM, figures: dict, simulated: bool) -> Summary:
    allowed = _figures(figures)

    def check(answer):
        if (_figures(answer.summary_fr) | _figures(answer.summary_en)) - allowed:
            raise ValueError("chiffre absent des donnees")

    payload = {**figures, "data_is_simulated": simulated}
    return llm.ask(_prompt("summary_v3"), payload, Summary, check)
