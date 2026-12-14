"""The CI script tests do not need Home Assistant."""

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations() -> None:
    """Override the Home Assistant fixture: nothing to enable here."""
