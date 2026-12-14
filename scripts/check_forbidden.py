"""Reject links to Claude conversations in a pull request or in the repository.

Usage:
  python scripts/check_forbidden.py text <file>...   check text files (title, body, commits)
  python scripts/check_forbidden.py repo             check every tracked file
"""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

# Built from pieces so that this file does not match its own patterns.
# The bare product page (domain + "/code", nothing after it) is tolerated: the
# tool that opens pull requests appends it as a footer. Any longer path, such as
# a conversation, session or project link, is rejected.
_DOMAIN = "claude" + r"\." + "ai" + r"(?!/code(?![/\w?#=&%-]))"
_TRAILER = "Claude" + "-Session" + ":"
PATTERNS = (
    (re.compile(_DOMAIN, re.IGNORECASE), "a link to the Claude web app"),
    (
        re.compile(rf"^[ \t]*{_TRAILER}", re.IGNORECASE | re.MULTILINE),
        "a session trailer",
    ),
)


def find(text: str) -> list[tuple[int, str]]:
    """Return (line number, reason) for each forbidden match."""
    return sorted(
        (text.count("\n", 0, match.start()) + 1, reason)
        for pattern, reason in PATTERNS
        for match in pattern.finditer(text)
    )


def check_files(paths: list[Path]) -> list[str]:
    """Return errors for the given files."""
    errors = []
    for path in paths:
        try:
            text = path.read_text("utf-8")
        except UnicodeDecodeError:
            continue
        errors.extend(
            f"{path}:{line}: contains {reason}" for line, reason in find(text)
        )
    return errors


def tracked_files() -> list[Path]:
    """Return the files tracked by git."""
    output = subprocess.run(
        ["git", "ls-files", "-z"], check=True, capture_output=True, text=True
    ).stdout
    return [Path(name) for name in output.split("\0") if name and Path(name).is_file()]


def main() -> int:
    """Run the check."""
    if len(sys.argv) < 2 or sys.argv[1] not in ("text", "repo"):
        print(__doc__)
        return 2
    paths = (
        tracked_files() if sys.argv[1] == "repo" else [Path(p) for p in sys.argv[2:]]
    )
    errors = check_files(paths)
    for error in errors:
        print(f"::error::{error}")
    if errors:
        print("Remove links to Claude conversations (see CLAUDE.md).")
        return 1
    print(f"No forbidden string found in {len(paths)} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
