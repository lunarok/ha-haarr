"""Tests for the changelog update."""

from scripts.update_changelog import MARKER, insert

NOTES = "## English\n\n### New features\n- A\n\n## Français\n\n### Nouveautés\n- A\n"


def test_insert_after_marker_newest_first() -> None:
    base = f"# Changelog\n\nIntro\n\n{MARKER}\n"
    first = insert(base, "0.1.0", "2026-12-14", NOTES)
    assert first == (
        f"# Changelog\n\nIntro\n\n{MARKER}\n\n## [0.1.0] - 2026-12-14\n\n"
        "### English\n\n#### New features\n- A\n\n### Français\n\n#### Nouveautés\n- A\n"
    )
    second = insert(first, "0.2.0", "2026-12-15", "## English\n\n- B\n")
    assert second.index("[0.2.0]") < second.index("[0.1.0]")


def test_insert_is_idempotent() -> None:
    once = insert(f"{MARKER}\n", "0.1.0", "2026-12-14", NOTES)
    assert insert(once, "0.1.0", "2026-12-14", NOTES) == once


def test_insert_without_marker_keeps_content() -> None:
    result = insert("Old notes\n", "0.1.0", "2026-12-14", NOTES)
    assert result.startswith("# Changelog\n")
    assert "Old notes" in result
