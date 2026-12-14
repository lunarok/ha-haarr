"""Check that every translation file has exactly the keys of strings.json.

Usage: python scripts/check_translations.py [integration_dir]
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

DEFAULT_DIR = Path("custom_components/haarr")
LANGUAGES = ("en", "fr")


def flatten(data: object, prefix: str = "") -> dict[str, object]:
    """Flatten nested dictionaries into dotted keys."""
    if not isinstance(data, dict):
        return {prefix: data}
    result: dict[str, object] = {}
    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        result.update(flatten(value, path))
    return result


def compare(reference: dict, translation: dict, language: str) -> list[str]:
    """Return human readable errors for one translation file."""
    ref_keys = flatten(reference)
    tr_keys = flatten(translation)
    errors = [
        f"{language}.json: missing key '{key}'"
        for key in sorted(ref_keys.keys() - tr_keys.keys())
    ]
    errors.extend(
        f"{language}.json: unexpected key '{key}' (not in strings.json)"
        for key in sorted(tr_keys.keys() - ref_keys.keys())
    )
    errors.extend(
        f"{language}.json: empty value for '{key}'"
        for key, value in sorted(tr_keys.items())
        if key in ref_keys and isinstance(value, str) and not value.strip()
    )
    return errors


def check(integration_dir: Path) -> list[str]:
    """Check all translation files of an integration."""
    reference = json.loads((integration_dir / "strings.json").read_text("utf-8"))
    errors: list[str] = []
    for language in LANGUAGES:
        path = integration_dir / "translations" / f"{language}.json"
        if not path.is_file():
            errors.append(f"{language}.json: file is missing")
            continue
        errors.extend(compare(reference, json.loads(path.read_text("utf-8")), language))
    return errors


def main() -> int:
    """Run the check."""
    integration_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DIR
    errors = check(integration_dir)
    for error in errors:
        print(f"::error::{error}")
    if not errors:
        print(f"Translations OK: {', '.join(LANGUAGES)} match strings.json")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
