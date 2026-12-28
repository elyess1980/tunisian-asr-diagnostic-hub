"""Tests for the Streamlit web interface helpers and app rendering."""
import csv
import io
import zipfile
from pathlib import Path

import pytest

from app import (
    build_deterministic_state,
    build_review_rows,
    compute_clip_metrics,
    export_powerbi_zip,
    export_review_csv,
    parse_uploaded_csv,
)
from orchestration.review import FIELDS
from scripts.export_powerbi import HEADERS
from tools.csv_loader import CsvError

SAMPLE_CSV = Path(__file__).resolve().parent.parent / "data" / "sample.csv"


def test_parse_uploaded_csv_valid():
    clips = parse_uploaded_csv(SAMPLE_CSV.read_bytes())
    assert len(clips) == 5
    assert clips[0].clip_id == "C001"


def test_parse_uploaded_csv_invalid_raises():
    with pytest.raises(CsvError):
        parse_uploaded_csv(b"wrong_col\n1\n")


def test_compute_clip_metrics_and_weekly():
    clips = parse_uploaded_csv(SAMPLE_CSV.read_bytes())
    metrics, weekly = compute_clip_metrics(clips)
    assert len(metrics) == 5
    assert "2026-W52" in weekly
    raw_wer, norm_wer = weekly["2026-W52"]
    assert 0.0 <= norm_wer <= raw_wer


def test_review_rows_and_csv_export():
    clips = parse_uploaded_csv(SAMPLE_CSV.read_bytes())
    state = build_deterministic_state(clips)
    decisions = {("C001", 0): {"decision": "oui", "gravite_corrigee": "critique"}}
    rows = build_review_rows(clips, state, decisions)
    assert rows
    first = rows[0]
    assert first["clip_id"] == "C001"
    assert first["decision"] == "oui"
    assert first["gravite_corrigee"] == "critique"

    csv_bytes = export_review_csv(rows)
    decoded = csv_bytes.decode("utf-8-sig")
    parsed = list(csv.DictReader(io.StringIO(decoded), delimiter=";"))
    assert len(parsed) == len(rows)
    assert list(parsed[0].keys()) == FIELDS


def test_export_powerbi_zip_contains_all_tables():
    clips = parse_uploaded_csv(SAMPLE_CSV.read_bytes())
    state = build_deterministic_state(clips)
    decisions = {
        (clip.clip_id, item["index"]): {"decision": "oui", "gravite_corrigee": ""}
        for clip in clips
        for item in state[clip.clip_id]["items"]
    }
    rows = build_review_rows(clips, state, decisions)
    zip_bytes = export_powerbi_zip(clips, state, rows)

    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        names = set(zf.namelist())
        assert names == {f"{table}.csv" for table in HEADERS}
        fact_errors = list(csv.DictReader(io.StringIO(zf.read("fact_errors.csv").decode("utf-8"))))
        assert len(fact_errors) == len(rows)
