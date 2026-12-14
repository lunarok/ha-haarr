"""Check that the manifest version is a SemVer above the latest release tag.

Usage: python scripts/check_version.py [manifest_path]
The latest tag is read from git (tags named v<major>.<minor>.<patch>).
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

DEFAULT_MANIFEST = Path("custom_components/haarr/manifest.json")
SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def parse(version: str) -> tuple[int, int, int, tuple]:
    """Parse a SemVer string into a sortable key (pre-releases sort first)."""
    match = SEMVER.match(version)
    if match is None:
        raise ValueError(f"'{version}' is not a valid SemVer version")
    major, minor, patch, pre = match.groups()
    if pre is None:
        pre_key: tuple = (1,)
    else:
        pre_key = (
            0,
            *(
                (0, int(part), "") if part.isdigit() else (1, 0, part)
                for part in pre.split(".")
            ),
        )
    return int(major), int(minor), int(patch), pre_key


def latest_tag(tags: list[str]) -> str | None:
    """Return the highest v<semver> tag, or None."""
    versions = [
        tag[1:] for tag in tags if tag.startswith("v") and SEMVER.match(tag[1:])
    ]
    if not versions:
        return None
    return max(versions, key=parse)


def check(version: str, tags: list[str]) -> str | None:
    """Return an error message, or None if the version is acceptable."""
    try:
        parse(version)
    except ValueError as err:
        return str(err)
    latest = latest_tag(tags)
    if latest is not None and parse(version) <= parse(latest):
        return (
            f"manifest.json version {version} must be greater than the latest "
            f"release v{latest}. Bump the version in this pull request."
        )
    return None


def main() -> int:
    """Run the check."""
    manifest = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_MANIFEST
    version = json.loads(manifest.read_text("utf-8"))["version"]
    tags = subprocess.run(
        ["git", "tag", "--list", "v*"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    if error := check(version, tags):
        print(f"::error::{error}")
        return 1
    print(
        f"Version OK: {version} (latest release: {('v' + latest) if (latest := latest_tag(tags)) else 'none'})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
