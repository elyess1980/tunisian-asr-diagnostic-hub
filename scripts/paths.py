"""Where results are written. Real data never goes to a folder that Git publishes."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO_FILES = {ROOT / "data" / "sample.csv", ROOT / "data" / "history.csv"}
PRIVATE = ROOT / "data" / "private"  # excluded from Git


@dataclass(frozen=True)
class Workspace:
    state: Path
    review: Path
    final: Path
    summary: Path
    audit: Path
    powerbi: Path
    private: bool


def workspace(input_file: str) -> Workspace:
    """Demo files keep the usual folders; a private file gets its own folders.
    Any other location is refused: its results could end up on GitHub."""
    source = Path(input_file).resolve()
    if source in DEMO_FILES:
        output = Path("data/output")
        return Workspace(output / "state.json", Path("data/review/revue.csv"), output / "final.csv",
                         output / "summary.md", output / "audit.log", Path("powerbi/data"), False)
    if source.is_relative_to(PRIVATE):
        base = PRIVATE / "output" / source.stem
        return Workspace(base / "state.json", base / "revue.csv", base / "final.csv",
                         base / "summary.md", base / "audit.log", base / "powerbi", True)
    raise ValueError("placez vos vraies donnees dans le dossier data\\private")
