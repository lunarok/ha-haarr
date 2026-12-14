"""Tests for the bilingual release notes."""

from pathlib import Path

from scripts.release_notes import check, extract

FILLED = """\
Some context for reviewers.

## English
<!-- What changes for users. -->
### New features
- Prowlarr sensors
### Bug fixes
-
### Breaking changes
-

## Français
### Nouveautés
- Capteurs Prowlarr
### Corrections
-
### Changements cassants
-

## Checklist
- [x] Tests
"""


def test_template_is_rejected() -> None:
    template = Path(".github/pull_request_template.md").read_text("utf-8")
    errors = check(template)
    assert len(errors) == 2
    assert all("is empty" in error for error in errors)


def test_missing_sections() -> None:
    assert len(check("")) == 2
    assert check("## English\n- Fix\n") == [
        "Missing section '## Français' in the pull request body."
    ]


def test_filled_body_passes() -> None:
    assert check(FILLED) == []
    assert check(FILLED.replace("\n", "\r\n")) == []


def test_comment_only_section_is_empty() -> None:
    body = "## English\n<!-- x -->\n### New features\n-\n## Français\n- Ok\n"
    assert check(body) == ["Section '## English' is empty: describe the changes."]


def test_extract_keeps_only_filled_subsections() -> None:
    assert extract(FILLED) == (
        "## English\n\n### New features\n- Prowlarr sensors\n\n"
        "## Français\n\n### Nouveautés\n- Capteurs Prowlarr\n"
    )
