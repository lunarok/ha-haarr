"""Tests for the translation key check."""

import json
from pathlib import Path

from scripts.check_translations import check, compare, flatten


def test_flatten() -> None:
    assert flatten({"a": {"b": "x", "c": {"d": "y"}}}) == {"a.b": "x", "a.c.d": "y"}


def test_compare_reports_missing_extra_and_empty() -> None:
    reference = {"config": {"step": {"user": {"title": "T", "description": "D"}}}}
    translation = {"config": {"step": {"user": {"title": " ", "extra": "E"}}}}
    errors = compare(reference, translation, "fr")
    assert "fr.json: missing key 'config.step.user.description'" in errors
    assert (
        "fr.json: unexpected key 'config.step.user.extra' (not in strings.json)"
        in errors
    )
    assert "fr.json: empty value for 'config.step.user.title'" in errors


def test_check_missing_file(tmp_path: Path) -> None:
    (tmp_path / "strings.json").write_text(json.dumps({"title": "X"}))
    (tmp_path / "translations").mkdir()
    (tmp_path / "translations" / "en.json").write_text(json.dumps({"title": "X"}))
    assert check(tmp_path) == ["fr.json: file is missing"]


def test_repository_translations_are_complete() -> None:
    assert check(Path("custom_components/haarr")) == []
