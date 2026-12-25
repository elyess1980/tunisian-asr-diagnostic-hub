import csv

import pytest

from agents.llm import AgentError, KeyRefused, QuotaExhausted
from orchestration.review import ReviewError, approved, audit, read_review, write_review
from orchestration.run import run
from tools.schemas import Clip


def clip(clip_id, reference="خمسين", hypothesis="خمسة"):
    return Clip(clip_id=clip_id, reference_text=reference, hypothesis_text=hypothesis,
                period_week="2026-W52", human_validated="")


def good(reference, hypothesis):
    return {"severity": "critical", "items": [{
        "index": 0, "reference": "50", "hypothesis": "5", "category": "number",
        "severity": "critical", "correction": "training_data"}]}


def failing(error):
    def analyse(reference, hypothesis):
        raise error
    return analyse


def decide(path, decision, severity=""):
    rows = read_review(path)
    for row in rows:
        row["decision"], row["gravite_corrigee"] = decision, severity
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def test_resume_does_not_redo(tmp_path):
    answers = [good, failing(QuotaExhausted())]
    state, stopped = run([clip("A"), clip("B")], lambda r, h: answers.pop(0)(r, h), tmp_path / "s.json")
    assert stopped and list(state) == ["A"]
    calls = []
    run([clip("A"), clip("B")], lambda r, h: calls.append(r) or good(r, h), tmp_path / "s.json")
    assert len(calls) == 1


def test_error_is_marked_then_retried(tmp_path):
    state, _ = run([clip("A")], failing(AgentError("x")), tmp_path / "s.json")
    assert state["A"]["status"] == "error"
    state, _ = run([clip("A")], good, tmp_path / "s.json")
    assert state["A"]["status"] == "done"


def test_bad_key_stops_the_run(tmp_path):
    with pytest.raises(KeyRefused):
        run([clip("A")], failing(KeyRefused("x")), tmp_path / "s.json")


def test_only_yes_is_final_and_decisions_survive(tmp_path):
    clips, path = [clip("A")], tmp_path / "revue.csv"
    state, _ = run(clips, good, tmp_path / "s.json")
    write_review(path, clips, state)
    final, figures = approved(clips, state, read_review(path))
    assert final == [] and figures["errors_waiting_for_review"] == 1
    decide(path, "oui", "moyen")
    write_review(path, clips, state)
    final, figures = approved(clips, state, read_review(path))
    assert [r["gravite"] for r in final] == ["moyen"]
    assert figures["word_error_rate_percent_reviewed_sentences"] == 100.0
    assert figures["approved_by_severity"] == {"medium": 1}
    decide(path, "non")
    assert approved(clips, state, read_review(path))[0] == []


def test_changed_sentence_cancels_old_approval(tmp_path):
    path = tmp_path / "revue.csv"
    state, _ = run([clip("A")], good, tmp_path / "s.json")
    write_review(path, [clip("A")], state)
    decide(path, "oui")
    final, figures = approved([clip("A", hypothesis="ستة")], state, read_review(path))
    assert final == [] and figures["sentences_fully_reviewed"] == 0


def test_unknown_decision_is_refused(tmp_path):
    clips, path = [clip("A")], tmp_path / "revue.csv"
    state, _ = run(clips, good, tmp_path / "s.json")
    write_review(path, clips, state)
    decide(path, "peut-etre")
    with pytest.raises(ReviewError):
        read_review(path)


def test_audit_logs_once_without_text(tmp_path):
    clips, path, log = [clip("A")], tmp_path / "revue.csv", tmp_path / "audit.log"
    state, _ = run(clips, good, tmp_path / "s.json")
    write_review(path, clips, state)
    decide(path, "oui")
    assert audit(log, read_review(path)) == 1
    assert audit(log, read_review(path)) == 0
    assert "خمسين" not in log.read_text(encoding="utf-8")
