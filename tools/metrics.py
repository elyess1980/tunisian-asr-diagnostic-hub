"""Deterministic WER, CER and number comparison. No AI here (rule 9)."""
import re
from collections import Counter
from dataclasses import dataclass

import jiwer

from tools.normalize import normalize
from tools.schemas import Clip

_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


@dataclass(frozen=True)
class ClipMetrics:
    clip_id: str
    period_week: str
    words_raw: int
    errors_raw: int
    wer_raw: float
    cer_raw: float
    words: int
    errors: int
    wer: float
    cer: float
    number_mismatch: bool


def _words(reference: str, hypothesis: str) -> tuple[int, int]:
    out = jiwer.process_words(reference, hypothesis)
    errors = out.substitutions + out.deletions + out.insertions
    return out.substitutions + out.deletions + out.hits, errors


def _numbers(text: str) -> Counter:
    return Counter(n.replace(",", ".") for n in _NUMBER.findall(text))


def measure(clip: Clip) -> ClipMetrics:
    reference, hypothesis = normalize(clip.reference_text), normalize(clip.hypothesis_text)
    if not reference:
        raise ValueError(f"{clip.clip_id} : reference sans aucun mot")
    words_raw, errors_raw = _words(clip.reference_text, clip.hypothesis_text)
    words, errors = _words(reference, hypothesis)
    return ClipMetrics(
        clip_id=clip.clip_id,
        period_week=clip.period_week,
        words_raw=words_raw,
        errors_raw=errors_raw,
        wer_raw=errors_raw / words_raw,
        cer_raw=jiwer.cer(clip.reference_text, clip.hypothesis_text),
        words=words,
        errors=errors,
        wer=errors / words,
        cer=jiwer.cer(reference, hypothesis),
        number_mismatch=_numbers(reference) != _numbers(hypothesis),
    )


def weekly_wer(results: list[ClipMetrics]) -> dict[str, tuple[float, float]]:
    """Week -> (raw WER, corrected WER): total errors divided by total words."""
    weeks: dict[str, list[ClipMetrics]] = {}
    for item in results:
        weeks.setdefault(item.period_week, []).append(item)
    return {
        week: (
            sum(i.errors_raw for i in items) / sum(i.words_raw for i in items),
            sum(i.errors for i in items) / sum(i.words for i in items),
        )
        for week, items in sorted(weeks.items())
    }
