import pytest

from scripts.paths import PRIVATE, ROOT, workspace


def test_demo_files_keep_usual_folders():
    paths = workspace(str(ROOT / "data" / "history.csv"))
    assert paths.powerbi.as_posix() == "powerbi/data" and not paths.private


def test_private_file_writes_only_inside_private():
    paths = workspace(str(PRIVATE / "client.csv"))
    outputs = [paths.state, paths.review, paths.final, paths.summary, paths.audit, paths.powerbi]
    assert paths.private and all(p.is_relative_to(PRIVATE) for p in outputs)
    assert "data/private/" in (ROOT / ".gitignore").read_text(encoding="utf-8").split()


def test_two_private_files_do_not_share_a_review():
    assert workspace(str(PRIVATE / "a.csv")).review != workspace(str(PRIVATE / "b.csv")).review


@pytest.mark.parametrize("path", [
    "client.csv", "data/client.csv", "data/private/../client.csv", "../sample.csv",
])
def test_other_locations_are_refused(path):
    with pytest.raises(ValueError):
        workspace(str(ROOT / path))
