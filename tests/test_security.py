import pytest

from scripts.scan_secrets import scan
from tools.csv_loader import CsvError, load_clips
from tools.pii import find_pii

HEADER = "clip_id,reference_text,hypothesis_text,period_week,human_validated\n"


@pytest.mark.parametrize("text", [
    "22123456", "22 123 456", "+216 22 123 456", "22-123-456", "٢٢١٢٣٤٥٦", "test@example.com",
])
def test_pii_found(text):
    assert find_pii(f"كلمني {text}")


@pytest.mark.parametrize("text", ["خلصت 50 دينار", "1500 دينار", "الساعة 10 و 30", "عام 2026"])
def test_normal_amounts_accepted(text):
    assert find_pii(text) is None


@pytest.mark.parametrize("row", ["C1,22123456,b,2026-W52,", "C1,a,22123456,2026-W52,"])
def test_file_refused_without_showing_number(tmp_path, row):
    path = tmp_path / "in.csv"
    path.write_text(HEADER + row + "\n", encoding="utf-8")
    with pytest.raises(CsvError) as caught:
        load_clips(path)
    assert "ligne 2" in str(caught.value)
    assert "22123456" not in str(caught.value)


def test_secret_scan(tmp_path):
    fake = "gsk_" + "a" * 40
    (tmp_path / "bad.py").write_text(f"KEY = '{fake}'", encoding="utf-8")
    (tmp_path / ".env").write_text(f"GROQ_API_KEY={fake}", encoding="utf-8")
    hits = scan(tmp_path)
    assert hits == ["bad.py ligne 1"]


def test_env_is_ignored_by_git():
    with open(".gitignore", encoding="utf-8") as handle:
        assert ".env" in handle.read().split()
