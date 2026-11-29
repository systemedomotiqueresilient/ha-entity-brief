"""0.11.1 (revue du catalogue) : export et validate réservées aux administrateurs."""

from __future__ import annotations

from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, MockUser

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import Unauthorized

from custom_components.entity_brief.const import CONF_OUTPUT_PATH, DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def _setup(hass: HomeAssistant, tmp_path: Path) -> None:
    entry = MockConfigEntry(domain=DOMAIN, options={CONF_OUTPUT_PATH: str(tmp_path / "e.yaml")})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


@pytest.mark.parametrize(
    ("service", "data"),
    [
        ("validate", {"path": "/config/configuration.yaml"}),
        ("validate", {"yaml": "a: 1"}),
        ("export", {"write": False}),
        ("export", {}),
    ],
)
async def test_non_admin_refused(
    hass: HomeAssistant, tmp_path: Path, hass_read_only_user: MockUser, service: str, data: dict
) -> None:
    await _setup(hass, tmp_path)
    with pytest.raises(Unauthorized):
        await hass.services.async_call(
            DOMAIN,
            service,
            data,
            blocking=True,
            return_response=service == "validate" or data.get("write") is False,
            context=Context(user_id=hass_read_only_user.id),
        )
    assert not (tmp_path / "e.yaml").exists()


async def test_admin_and_internal_calls_allowed(
    hass: HomeAssistant, tmp_path: Path, hass_admin_user: MockUser
) -> None:
    await _setup(hass, tmp_path)
    result = await hass.services.async_call(
        DOMAIN,
        "validate",
        {"yaml": "a: 1"},
        blocking=True,
        return_response=True,
        context=Context(user_id=hass_admin_user.id),
    )
    assert "valid" in result
    # Sans utilisateur (automatisation, Package Keeper) : autorisé
    await hass.services.async_call(DOMAIN, "export", {}, blocking=True)
    assert (tmp_path / "e.yaml").exists()
