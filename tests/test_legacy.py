"""0.11.0 : Entity Brief reprend les réglages de l'ancienne Entity Inventory."""

from __future__ import annotations

from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant import config_entries
from homeassistant.core import HomeAssistant

from custom_components.entity_brief.admin_phone import CONF_ADMIN_NOTIFY_TARGET
from custom_components.entity_brief.config_flow import _renamed_path, legacy_entry
from custom_components.entity_brief.const import CONF_OUTPUT_PATH, DOMAIN

MOBILE = "notify.mobile_app_pixel_9"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


def _defaults(result: dict) -> dict:
    values = {}
    for key in result["data_schema"].schema:
        if callable(getattr(key, "default", None)):
            values[str(key)] = key.default()
        if key == CONF_ADMIN_NOTIFY_TARGET:
            values[str(key)] = (key.description or {}).get("suggested_value")
    return values


def test_renamed_path() -> None:
    assert _renamed_path("/share/entity_inventory.yaml") == "/share/entity_brief.yaml"
    assert _renamed_path("/share/entity_inventory_salon.yaml") == "/share/entity_brief_salon.yaml"
    assert _renamed_path("/share/maison.yaml") == "/share/maison.yaml"
    assert _renamed_path("entity_inventory.yaml") == "entity_brief.yaml"


async def test_settings_taken_over(hass: HomeAssistant, tmp_path: Path) -> None:
    hass.config.language = "fr"
    old = MockConfigEntry(
        domain="entity_inventory",
        data={CONF_ADMIN_NOTIFY_TARGET: MOBILE},
        options={
            CONF_OUTPUT_PATH: str(tmp_path / "entity_inventory.yaml"),
            "include_config": True,
            "include_diagnostic": False,
            "excluded_integrations": ["mqtt"],
            "redact_emails": True,
            "include_packages": False,
            "area_buttons": False,
        },
    )
    old.add_to_hass(hass)
    assert legacy_entry(hass) is old
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    values = _defaults(result)
    assert values[CONF_OUTPUT_PATH] == str(tmp_path / "entity_brief.yaml")
    assert values["include_config"] is True and values["include_packages"] is False
    assert values["excluded_integrations"] == ["mqtt"]
    assert values[CONF_ADMIN_NOTIFY_TARGET] == MOBILE
    assert "Entity Inventory" in result["description_placeholders"]["imported"]


async def test_foreign_entity_inventory_ignored(hass: HomeAssistant) -> None:
    """L'autre « Entity Inventory », même domaine : jamais reprise."""
    MockConfigEntry(domain="entity_inventory", options={"columns": ["state"]}).add_to_hass(hass)
    assert legacy_entry(hass) is None
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["description_placeholders"]["imported"] == ""
