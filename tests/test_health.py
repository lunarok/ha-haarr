"""Tests for the health filters: indexer failure delay and ignored checks."""

from __future__ import annotations

from collections.abc import Callable

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import DOMAIN
from custom_components.haarr.coordinator import oldest_failure

from .conftest import mock_sonarr


def _sources(issue_registry: ir.IssueRegistry) -> set[str]:
    return {
        issue.translation_placeholders["message"].split(":")[0]
        for issue in issue_registry.issues.values()
        if issue.domain == DOMAIN
    }


@pytest.mark.parametrize(
    ("now", "options", "expected"),
    [
        # Default: the indexer fails since 09:00, less than 3 days.
        ("2026-12-14T12:00:00Z", {}, {"Indexers have no definition and will not work"}),
        # Three days later the failure becomes a repair.
        (
            "2026-12-17T09:00:00Z",
            {},
            {
                "Indexers have no definition and will not work",
                "Indexers unavailable due to failures",
            },
        ),
        # 0 days: at once; nothing ignored: Allowed Hosts shows up too.
        (
            "2026-12-14T12:00:00Z",
            {"indexer_failure_days": 0, "ignored_health_checks": []},
            {
                "Indexers have no definition and will not work",
                "Indexers unavailable due to failures",
                "Allowed Hosts is not configured",
            },
        ),
        # Everything that remains can be ignored: the health sensor turns off.
        (
            "2026-12-14T12:00:00Z",
            {
                "ignored_health_checks": [
                    "IndexerNoDefinitionCheck",
                    "AllowedHostsCheck",
                ]
            },
            set(),
        ),
    ],
)
async def test_health_filters(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    issue_registry: ir.IssueRegistry,
    freezer: FrozenDateTimeFactory,
    now: str,
    options: dict,
    expected: set[str],
) -> None:
    freezer.move_to(now)
    entry = make_entry("sonarr", options=options)
    entry.add_to_hass(hass)
    mock_sonarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert _sources(issue_registry) == expected
    state = hass.states.get("binary_sensor.sonarr_health")
    assert state.state == ("on" if expected else "off")
    # Every message stays visible in the attributes.
    assert len(state.attributes["messages"]) == 4


def test_oldest_failure(freezer: FrozenDateTimeFactory) -> None:
    freezer.move_to("2026-12-14T12:00:00Z")
    assert oldest_failure([]) is None
    start = oldest_failure(
        [
            {
                "disabledTill": "2026-12-15T00:00:00Z",
                "initialFailure": "2026-12-13T00:00:00Z",
            },
            {
                "disabledTill": "2026-12-15T00:00:00Z",
                "initialFailure": "2026-12-10T00:00:00Z",
            },
            # No longer disabled: not counted.
            {
                "disabledTill": "2026-12-01T00:00:00Z",
                "initialFailure": "2026-11-01T00:00:00Z",
            },
            {"disabledTill": None, "initialFailure": "2026-10-01T00:00:00Z"},
            {"disabledTill": "2026-12-15T00:00:00Z"},
        ]
    )
    assert start.isoformat() == "2026-12-10T00:00:00+00:00"
