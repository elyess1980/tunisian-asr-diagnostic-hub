import pytest

from tools.csv_loader import CsvError, load_clips

HEADER = "clip_id,reference_text,hypothesis_text,period_week,human_validated\n"
GOOD = "C1,برشا,برشا,2026-W52,\n"


def write(tmp_path, content, encoding="utf-8"):
    path = tmp_path / "in.csv"
    path.write_text(content, encoding=encoding)
    return path


def errors(tmp_path, content, **kwargs):
    with pytest.raises(CsvError) as caught:
        load_clips(write(tmp_path, content, **kwargs))
    return " | ".join(caught.value.errors)


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_valid_file(tmp_path, encoding):
    clips = load_clips(write(tmp_path, HEADER + GOOD, encoding))
    assert clips[0].reference_text == "برشا"
    assert clips[0].human_validated is None


@pytest.mark.parametrize("raw,expected", [("true", True), ("FALSE", False), ("", None)])
def test_human_validated(tmp_path, raw, expected):
    clips = load_clips(write(tmp_path, HEADER + f"C1,a,b,2026-W52,{raw}\n"))
    assert clips[0].human_validated is expected


def test_empty_hypothesis_accepted(tmp_path):
    assert load_clips(write(tmp_path, HEADER + "C1,a,,2026-W52,\n"))[0].hypothesis_text == ""


def test_missing_column(tmp_path):
    assert "period_week" in errors(tmp_path, "clip_id,reference_text,hypothesis_text,human_validated\n")


@pytest.mark.parametrize("row,expected", [
    ("C1,,b,2026-W52,", "ligne 2, reference_text"),
    (",a,b,2026-W52,", "clip_id"),
    ("C1,a,b,2026-52,", "period_week"),
    ("C1,a,b,2025-W53,", "n'existe pas"),
    ("C1,a,b,2026-W52,oui", "human_validated"),
    ("C1,a,b,2026-W52", "nombre de valeurs"),
    ("C1,a,x,b,2026-W52,", "nombre de valeurs"),
])
def test_bad_row(tmp_path, row, expected):
    assert expected in errors(tmp_path, HEADER + row + "\n")


def test_duplicate_id(tmp_path):
    assert "double" in errors(tmp_path, HEADER + GOOD + GOOD)


def test_no_rows(tmp_path):
    assert "aucune ligne" in errors(tmp_path, HEADER)


def test_not_utf8(tmp_path):
    assert "UTF-8" in errors(tmp_path, HEADER + "C1,é,é,2026-W52,\n", encoding="cp1252")


def test_missing_file(tmp_path):
    with pytest.raises(CsvError):
        load_clips(tmp_path / "none.csv")


def test_error_hides_sentence(tmp_path):
    assert "SECRET" not in errors(tmp_path, HEADER + "C1,SECRET,b,bad,\n")
