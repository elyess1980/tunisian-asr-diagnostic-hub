"""Look for Groq keys in project files. Never prints the key."""
import re
import sys
from pathlib import Path

KEY = re.compile(rb"gsk_[A-Za-z0-9]{20,}")
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}


def scan(root: Path) -> list[str]:
    hits = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        # .env is the one place meant to hold the key; .gitignore excludes it.
        if not path.is_file() or SKIP_DIRS & set(relative.parts) or relative.name == ".env":
            continue
        for number, line in enumerate(path.read_bytes().splitlines(), start=1):
            if KEY.search(line):
                hits.append(f"{relative.as_posix()} ligne {number}")
    return hits


def main() -> int:
    hits = scan(Path.cwd())
    if hits:
        print("ALERTE : cle trouvee")
        for hit in hits:
            print(f"  - {hit}")
        return 1
    print("OK : aucune cle Groq trouvee")
    return 0


if __name__ == "__main__":
    sys.exit(main())
