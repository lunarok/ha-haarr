"""Tests for the forbidden strings check."""

from pathlib import Path

from scripts.check_forbidden import check_files, find, tracked_files

DOMAIN = "claude" + ".ai"
TRAILER = "Claude" + "-Session" + ":"


def test_find_domain_any_case() -> None:
    assert find(f"See https://{DOMAIN}/x") == [(1, "a link to the Claude web app")]
    assert find("ok\n" + DOMAIN.upper()) == [(2, "a link to the Claude web app")]


def test_find_trailer_only_at_line_start() -> None:
    assert find(f"Fix\n\n{TRAILER} abc") == [(3, "a session trailer")]
    assert find(f"mentions {TRAILER} inline") == []


def test_allowed_text() -> None:
    assert find("Co-Authored-By: Claude <noreply@anthropic.com>") == []
    assert find("Read CLAUDE.md and claude.com") == []


def test_check_files(tmp_path: Path) -> None:
    bad = tmp_path / "body.md"
    bad.write_text(f"Link: {DOMAIN}/code")
    good = tmp_path / "title.txt"
    good.write_text("Add CI")
    assert check_files([good]) == []
    assert check_files([bad, good]) == [
        f"{bad}:1: contains a link to the Claude web app"
    ]


def test_repository_is_clean() -> None:
    assert check_files(tracked_files()) == []
