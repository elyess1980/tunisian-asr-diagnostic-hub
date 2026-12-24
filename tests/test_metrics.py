import pytest

from tools.metrics import measure, weekly_wer
from tools.normalize import normalize
from tools.schemas import Clip


def run(reference, hypothesis, clip_id="C1"):
    return measure(Clip(clip_id=clip_id, reference_text=reference, hypothesis_text=hypothesis,
                        period_week="2026-W52", human_validated=""))


@pytest.mark.parametrize("reference,hypothesis,wer,mismatch", [
    ("خلصت فاتورة الستاغ خمسين دينار", "خلصت فاتورة الستاغ خمسة دينار", 0.20, True),
    ("ما نحبش نأجل الموعد", "نحب نأجل الموعد", 0.50, False),
    ("برشا ناس في صفاقس", "برشة ناس في صفاقس", 0.25, False),
    ("توا نكلمك", "", 1.0, False),
    ("توا نكلمك", "توا نكلمك", 0.0, False),
])
def test_accepted_criteria(reference, hypothesis, wer, mismatch):
    result = run(reference, hypothesis)
    assert result.wer == pytest.approx(wer)
    assert result.number_mismatch is mismatch


def test_identical_cer_is_zero():
    assert run("توا نكلمك", "توا نكلمك").cer == 0


@pytest.mark.parametrize("left,right", [
    ("STEG", "ستاغ"), ("الـ STEG", "الستاغ"), ("SONEDE", "الصوناد"), ("50", "خمسين"), ("٥", "خمسة"),
    ("ما نحبش", "مانحبش"), ("دينار.", "دينار"), ("أنا", "انا"),
])
def test_equivalent_writings(left, right):
    result = run(left, right)
    assert result.wer == 0
    assert result.wer_raw > 0


def test_decimal_is_not_destroyed():
    assert normalize("1.5") != normalize("15")
    assert run("1.5 دينار", "15 دينار").number_mismatch


def test_weekly_wer_uses_totals():
    results = [run("a", "b", "C1"), run("a b c d e f g h i", "a b c d e f g h i", "C2")]
    assert weekly_wer(results)["2026-W52"] == pytest.approx((0.1, 0.1))


def test_number_with_article_is_detected():
    assert run("مع العشرة", "مع العشرين").number_mismatch
