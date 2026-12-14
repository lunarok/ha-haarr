"""Insert the notes of a release at the top of CHANGELOG.md.

Usage: python scripts/update_changelog.py <version> <date> < notes.md
"""

from __future__ import annotations

from pathlib import Path
import sys

CHANGELOG = Path("CHANGELOG.md")
HEADER = "# Changelog\n"
MARKER = "<!-- releases -->"


def insert(changelog: str, version: str, date: str, notes: str) -> str:
    """Return the changelog with the release section added after the marker."""
    title = f"## [{version}] - {date}"
    if title in changelog:
        return changelog
    # Demote the notes headings by one level under the version heading.
    body = "\n".join(
        f"#{line}" if line.startswith("##") else line
        for line in notes.strip().splitlines()
    )
    section = f"{title}\n\n{body}\n"
    if MARKER not in changelog:
        changelog = f"{HEADER}\n{MARKER}\n{changelog}"
    head, tail = changelog.split(MARKER, 1)
    tail = tail.lstrip("\n")
    return f"{head}{MARKER}\n\n{section}" + (f"\n{tail}" if tail else "")


def main() -> int:
    """Update CHANGELOG.md in place."""
    version, date = sys.argv[1], sys.argv[2]
    current = CHANGELOG.read_text("utf-8") if CHANGELOG.is_file() else ""
    CHANGELOG.write_text(insert(current, version, date, sys.stdin.read()), "utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
