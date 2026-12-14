"""Tests for the version bump check."""

import json
from pathlib import Path

import pytest

from scripts.check_version import check, latest_tag, parse


def test_parse_orders_prereleases_first() -> None:
    assert parse("1.0.0-beta.1") < parse("1.0.0")
    assert parse("1.0.0-alpha") < parse("1.0.0-beta")
    assert parse("1.0.0-beta.2") < parse("1.0.0-beta.10")
    assert parse("0.9.9") < parse("0.10.0")


@pytest.mark.parametrize("version", ["1.0", "v1.0.0", "01.0.0", "1.0.0+build"])
def test_parse_rejects_invalid(version: str) -> None:
    with pytest.raises(ValueError, match="SemVer"):
        parse(version)


def test_latest_tag_ignores_other_tags() -> None:
    assert latest_tag(["v0.1.0", "v0.10.0", "v0.9.0", "nightly", "v1"]) == "0.10.0"
    assert latest_tag([]) is None


def test_check() -> None:
    assert check("0.0.1", []) is None
    assert check("0.2.0", ["v0.1.0"]) is None
    assert "must be greater" in check("0.1.0", ["v0.1.0"])
    assert "must be greater" in check("0.0.9", ["v0.1.0"])
    assert "not a valid SemVer" in check("0.1", [])


def test_repository_manifest_is_semver() -> None:
    manifest = json.loads(Path("custom_components/haarr/manifest.json").read_text())
    parse(manifest["version"])
