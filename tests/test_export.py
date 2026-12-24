from orchestration.run import fingerprint
from scripts.export_powerbi import HEADERS, build, write
from tools.csv_loader import load_clips
from tools.schemas import Clip


def clip(clip_id):
    return Clip(clip_id=clip_id, reference_text="خمسين دينار", hypothesis_text="خمسة دينار",
                period_week="2026-W52", human_validated="")


def test_only_approved_and_reviewed(tmp_path):
    clips = [clip("A"), clip("B"), clip("C")]
    item = {"index": 0, "category": "number", "severity": "critical"}
    state = {c.clip_id: {"status": "done", "fingerprint": fingerprint(c), "items": [item]} for c in clips}
    rows = [{"clip_id": c.clip_id, "index": "0", "empreinte": fingerprint(c), "categorie": "number",
             "gravite": "critique", "gravite_corrigee": "", "correction": "training_data",
             "decision": d} for c, d in zip(clips, ["oui", "non", ""])]
    tables = build(clips, state, rows)
    assert [r["clip_id"] for r in tables["fact_errors"]] == ["A"]
    assert [r["clip_id"] for r in tables["fact_clips"]] == ["A", "B"]
    write(tables, tmp_path)
    for name, header in HEADERS.items():
        assert (tmp_path / f"{name}.csv").read_text(encoding="utf-8").splitlines()[0] == ",".join(header)


def test_history_file_is_valid():
    clips = load_clips("data/history.csv")
    assert len(clips) == 20
    assert len({c.period_week for c in clips}) == 4
    assert all(5 <= len(c.reference_text.split()) <= 20 for c in clips if c.clip_id.startswith("H"))
