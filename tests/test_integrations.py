"""0.12.0 : fichier des intégrations (une fiche d'identité par intégration installée)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, MockUser
import yaml

from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er, issue_registry as ir

from custom_components.entity_brief import integrations as integrations_mod
from custom_components.entity_brief.const import (
    CONF_EXCLUDED_INTEGRATIONS,
    CONF_OUTPUT_PATH,
    DOMAIN,
)
from custom_components.entity_brief.integrations import (
    async_build_integrations,
    dump_integrations,
    integrations_path,
)

DESCRIPTIONS = {
    DOMAIN: {
        "export": {"fields": {"areas": {}, "write": {}, "integrations": {}}},
        "validate": {"fields": {"yaml": {}, "path": {}}},
    },
    "sun": {"refresh": {"fields": {"advanced": {"fields": {"when": {"required": True}}}}}},
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture(autouse=True)
def descriptions():
    """Descriptions des actions maîtrisées (celles du cœur exigent des paquets absents ici)."""

    async def fake(_hass):
        return DESCRIPTIONS

    with patch.object(integrations_mod, "async_get_all_descriptions", fake):
        yield


async def _setup(hass: HomeAssistant, tmp_path: Path, **options) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        options={CONF_OUTPUT_PATH: str(tmp_path / "entity_brief.yaml"), **options},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def test_paths() -> None:
    main = Path("/share/entity_brief.yaml")
    assert integrations_path(main).name == "entity_brief_integrations.yaml"
    assert (
        integrations_path(main, ["zha", "mqtt"]).name == "entity_brief_integrations_zha_mqtt.yaml"
    )


async def test_fiches_without_secrets(hass: HomeAssistant, tmp_path: Path) -> None:
    entry = await _setup(hass, tmp_path)
    other = MockConfigEntry(
        domain="sun",
        title="Compte moi@example.com",
        data={"token": "SECRET-123", "password": "hunter2"},
        options={"host": "192.168.1.10"},
    )
    other.add_to_hass(hass)
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor", DOMAIN, "cachee", disabled_by=er.RegistryEntryDisabler.USER
    )
    registry.async_get_or_create("sensor", "integration_disparue", "x")
    ir.async_create_issue(
        hass,
        DOMAIN,
        "test_issue",
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="watchman_scans_export",
    )

    data = await async_build_integrations(hass, {}, version="0.12.0")
    fiches = data["integrations"]
    text = dump_integrations(data)

    mine = fiches[DOMAIN]
    assert mine["source"] == "custom" and mine["setup"] == "ui"
    assert mine["repository"] == "https://github.com/systemedomotiqueresilient/ha-entity-brief"
    assert "custom_components/entity_brief" in mine["code"]
    assert mine["actions"]["export"]["fields"] == ["areas", "integrations", "write"]
    assert "required" not in mine["actions"]["export"]
    assert mine["entries"][0]["state"] == "loaded"
    assert {"id": "sensor.entity_brief_cachee", "by": "user"} in mine["entities"]["disabled"]
    assert mine["entities"]["active"] >= 1
    assert mine["repairs"] == [
        {"id": "test_issue", "severity": "warning", "key": "watchman_scans_export"}
    ]

    sun = fiches["sun"]
    assert sun["source"] == "core" and sun["version"] == HA_VERSION
    assert sun["code"].endswith(f"/tree/{HA_VERSION}/homeassistant/components/sun")
    assert sun["entries"] == [{"title": "Compte [email]", "state": "not_loaded"}]

    assert fiches["integration_disparue"]["source"] == "missing"
    for secret in ("SECRET-123", "hunter2", "192.168.1.10", "moi@example.com"):
        assert secret not in text
    assert data["meta"]["counts"]["custom"] >= 1
    assert yaml.safe_load(text)["integrations"][DOMAIN]["name"] == "Entity Brief"


async def test_index_points_to_each_fiche(hass: HomeAssistant, tmp_path: Path) -> None:
    await _setup(hass, tmp_path)
    MockConfigEntry(domain="sun").add_to_hass(hass)
    text = dump_integrations(await async_build_integrations(hass, {}))
    lines = text.splitlines()
    index = yaml.safe_load(text)["index"]
    assert index
    for domain, start in index.items():
        assert lines[start - 1] == f"  {domain}:"
    # Chaque fiche se termine par la ligne de l'index, qui renvoie bien à elle
    for line in lines:
        if line.startswith("  # fin de "):
            domain = line.split()[3]
            target = int(line.rsplit(" ", 1)[1])
            assert lines[target - 1] == f"  {domain}: {index[domain]}"


async def test_scope_exclusions_and_redaction_option(hass: HomeAssistant, tmp_path: Path) -> None:
    await _setup(hass, tmp_path)
    MockConfigEntry(domain="sun", title="moi@example.com").add_to_hass(hass)
    data = await async_build_integrations(hass, {CONF_EXCLUDED_INTEGRATIONS: ["sun"]})
    assert "sun" not in data["integrations"] and data["meta"]["excluded"] == 1
    data = await async_build_integrations(hass, {"redact_emails": False}, ["sun"])
    assert list(data["integrations"]) == ["sun"] and data["meta"]["scope"] == ["sun"]
    assert data["integrations"]["sun"]["entries"][0]["title"] == "moi@example.com"
    assert dump_integrations({"meta": {}, "integrations": {}}).endswith("integrations: {}\n")


async def test_descriptions_failure_keeps_actions(hass: HomeAssistant, tmp_path: Path) -> None:
    await _setup(hass, tmp_path)

    async def broken(_hass):
        raise ModuleNotFoundError("paquet absent")

    with patch.object(integrations_mod, "async_get_all_descriptions", broken):
        data = await async_build_integrations(hass, {}, [DOMAIN])
    assert set(data["integrations"][DOMAIN]["actions"]) == {"export", "validate"}


async def test_full_export_writes_integrations_file(hass: HomeAssistant, tmp_path: Path) -> None:
    await _setup(hass, tmp_path)
    result = await hass.services.async_call(
        DOMAIN, "export", {}, blocking=True, return_response=True
    )
    assert result["integrations_path"] == str(tmp_path / "entity_brief_integrations.yaml")
    assert (tmp_path / "entity_brief_integrations.yaml").exists()
    main = (tmp_path / "entity_brief.yaml").read_text(encoding="utf-8")
    assert "_integrations.yaml" in main  # la consigne de l'inventaire principal

    # Export ciblé sur une pièce : le fichier des intégrations n'est pas réécrit
    (tmp_path / "entity_brief_integrations.yaml").unlink()
    from homeassistant.helpers import area_registry as ar

    area = ar.async_get(hass).async_create("Salon")
    await hass.services.async_call(DOMAIN, "export", {"areas": [area.id]}, blocking=True)
    assert not (tmp_path / "entity_brief_integrations.yaml").exists()


async def test_service_targeted_integrations(
    hass: HomeAssistant, tmp_path: Path, hass_read_only_user: MockUser
) -> None:
    await _setup(hass, tmp_path)
    result = await hass.services.async_call(
        DOMAIN, "export", {"integrations": [DOMAIN]}, blocking=True, return_response=True
    )
    assert result["scope"] == {"integrations": [DOMAIN]} and result["integrations"] == 1
    assert (tmp_path / "entity_brief_integrations_entity_brief.yaml").exists()
    assert not (tmp_path / "entity_brief.yaml").exists()  # pas d'inventaire

    result = await hass.services.async_call(
        DOMAIN,
        "export",
        {"integrations": [DOMAIN], "write": False},
        blocking=True,
        return_response=True,
    )
    assert "integrations:" in result["yaml"]

    with pytest.raises(ServiceValidationError, match="inconnue"):
        await hass.services.async_call(
            DOMAIN, "export", {"integrations": ["nexiste_pas"]}, blocking=True
        )
    with pytest.raises(ServiceValidationError, match="ne se combine pas"):
        await hass.services.async_call(
            DOMAIN, "export", {"integrations": [DOMAIN], "domains": ["light"]}, blocking=True
        )


async def test_panel_integrations(
    hass: HomeAssistant, tmp_path: Path, hass_ws_client, hass_read_only_access_token
) -> None:
    await _setup(hass, tmp_path)
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/overview"})
    choices = (await ws.receive_json())["result"]["choices"]["integrations"]
    assert {"id": DOMAIN, "name": "Entity Brief (entity_brief)"} in choices

    await ws.send_json_auto_id({"type": f"{DOMAIN}/generate_integrations"})
    result = (await ws.receive_json())["result"]
    assert result["name"] == "entity_brief_integrations.yaml" and "authSig=" in result["url"]

    await ws.send_json_auto_id(
        {"type": f"{DOMAIN}/generate_integrations", "integrations": [DOMAIN]}
    )
    assert (await ws.receive_json())["result"]["name"] == (
        "entity_brief_integrations_entity_brief.yaml"
    )

    await ws.send_json_auto_id(
        {"type": f"{DOMAIN}/generate_integrations", "integrations": ["nexiste_pas"]}
    )
    assert (await ws.receive_json())["error"]["code"] == "unknown_integration"

    user_ws = await hass_ws_client(hass, hass_read_only_access_token)
    await user_ws.send_json_auto_id({"type": f"{DOMAIN}/generate_integrations"})
    assert (await user_ws.receive_json())["error"]["code"] == "unauthorized"


async def test_destination_problem_is_reported(hass: HomeAssistant, tmp_path: Path) -> None:
    entry = await _setup(hass, tmp_path)
    from custom_components.entity_brief.runner import async_write_integrations
    from homeassistant.exceptions import HomeAssistantError

    with (
        patch(
            "custom_components.entity_brief.runner.destination_problem",
            return_value=("dir_missing", "/nulle/part"),
        ),
        pytest.raises(HomeAssistantError),
    ):
        await async_write_integrations(hass, entry)


async def test_platform_only_yaml_counts_as_yaml(hass: HomeAssistant, tmp_path: Path) -> None:
    """Une intégration chargée seulement comme plateforme YAML (« sensor: - platform:
    command_line ») est « yaml », pas « installed » ; sa réparation sans gravité ni
    clé distincte reste réduite à son identifiant."""
    await _setup(hass, tmp_path)
    hass.config.components.add("command_line.sensor")
    er.async_get(hass).async_get_or_create("sensor", "command_line", "cmd")
    ir.async_create_issue(
        hass, "command_line", "cle", is_fixable=False,
        severity=ir.IssueSeverity.ERROR, translation_key="cle",
    )
    fiche = (await async_build_integrations(hass, {}))["integrations"]["command_line"]
    assert fiche["setup"] == "yaml"
    assert fiche["repairs"] == [{"id": "cle", "severity": "error"}]
