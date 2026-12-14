"""Check and extract the bilingual release notes of a pull request body.

Usage:
  python scripts/release_notes.py check < body.md
  python scripts/release_notes.py extract < body.md > notes.md
"""

from __future__ import annotations

import re
import sys

SECTIONS = ("English", "Français")
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
H2 = re.compile(r"^##\s+(.+?)\s*$")
H3 = re.compile(r"^###\s+")
EMPTY_BULLET = re.compile(r"^\s*[-*]\s*$")


def split_sections(body: str) -> dict[str, list[str]]:
    """Return the lines of each level 2 section, without HTML comments."""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in COMMENT.sub("", body.replace("\r\n", "\n")).split("\n"):
        if match := H2.match(line):
            current = match.group(1)
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def has_content(lines: list[str]) -> bool:
    """Tell whether a section holds text beyond sub-headings and empty bullets."""
    return any(
        line.strip() and not H3.match(line) and not EMPTY_BULLET.match(line)
        for line in lines
    )


def clean(lines: list[str]) -> str:
    """Drop empty bullets, sub-headings left without content and extra blanks."""
    kept = [line.rstrip() for line in lines if not EMPTY_BULLET.match(line)]
    result: list[str] = []
    for index, line in enumerate(kept):
        if H3.match(line):
            following = []
            for nxt in kept[index + 1 :]:
                if H3.match(nxt):
                    break
                following.append(nxt)
            if not any(item.strip() for item in following):
                continue
        if not line.strip() and (not result or not result[-1].strip()):
            continue
        result.append(line)
    while result and not result[-1].strip():
        result.pop()
    return "\n".join(result)


def check(body: str) -> list[str]:
    """Return the errors of a pull request body."""
    sections = split_sections(body or "")
    errors = []
    for name in SECTIONS:
        if name not in sections:
            errors.append(f"Missing section '## {name}' in the pull request body.")
        elif not has_content(sections[name]):
            errors.append(f"Section '## {name}' is empty: describe the changes.")
    return errors


def extract(body: str) -> str:
    """Return the release notes: the English and French sections."""
    sections = split_sections(body or "")
    parts = [
        f"## {name}\n\n{clean(sections[name])}" for name in SECTIONS if name in sections
    ]
    return "\n\n".join(parts) + "\n"


def main() -> int:
    """Run the command given on the command line."""
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    body = sys.stdin.read()
    if command == "extract":
        sys.stdout.write(extract(body))
        return 0
    errors = check(body)
    for error in errors:
        print(f"::error::{error}")
    if not errors:
        print("Release notes OK: English and French sections are filled in.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
