"""0.13.0 : automatisations de la pièce après un export ciblé, sans rien écrire."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
import yaml

from custom_components.entity_brief.automations import automation_text, editor_automations
from custom_components.entity_brief.const import CONF_OUTPUT_PATH, DOMAIN

CONFIG = {
    "id": "1700000000000",
    "alias": "Extinction forcée",
    "triggers": [{"trigger": "state", "entity_id": "light.essai", "to": "on"}],
    "actions": [{"action": "light.turn_off", "target": {"entity_id": "light.essai"}}],
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def _setup(hass: HomeAssistant, tmp_path: Path) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN, options={CONF_OUTPUT_PATH: str(tmp_path / "entity_brief.yaml")}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _automations(hass: HomeAssistant) -> str:
    area = ar.async_get(hass).async_create("Pièce test")
    reg = er.async_get(hass)
    a = reg.async_get_or_create("automation", "automation", "111", suggested_object_id="b_en_panne")
    reg.async_update_entity(a.entity_id, area_id=area.id)
    hass.states.async_set(a.entity_id, "unavailable", {"friendly_name": "B en panne", "id": "111"})
    b = reg.async_get_or_create("automation", "automation", "222", suggested_object_id="a_sans_piece")
    hass.states.async_set(b.entity_id, "on", {"friendly_name": "A sans pièce", "id": "222"})
    c = reg.async_get_or_create("automation", "automation", "333", suggested_object_id="c_ok")
    reg.async_update_entity(c.entity_id, area_id=area.id)
    hass.states.async_set(c.entity_id, "off", {"id": "333"})
    # Une entité d'une autre plateforme n'est pas listée
    reg.async_get_or_create("switch", "demo", "x", suggested_object_id="autre")
    return area.id


async def test_editor_automations(hass: HomeAssistant) -> None:
    area_id = _automations(hass)
    items = editor_automations(hass)
    assert [(i["id"], i["name"], i["area"], i["unavailable"]) for i in items] == [
        ("111", "B en panne", area_id, True),
        ("222", "A sans pièce", None, False),
        ("333", "automation.c_ok", area_id, False),
    ]


@pytest.mark.parametrize(("lang", "pk", "expected", "absent"), [
    ("fr", True, "coller dans Package Keeper", "même id"),
    ("fr", False, "avec le même id", "Package Keeper"),
    ("en", True, "paste it into Package Keeper", "same id"),
    ("en-GB", False, "with the same id", "Package Keeper"),
])
def test_automation_text(lang: str, pk: bool, expected: str, absent: str) -> None:
    text = automation_text(CONFIG, lang=lang, package_keeper=pk)
    header = [line for line in text.splitlines() if line.startswith("#")]
    assert "Extinction forcée" in header[0]
    joined = " ".join(header)
    assert expected in joined and absent not in joined
    assert yaml.safe_load(text) == [CONFIG]
    assert "\n  triggers:\n    - trigger: state" in text  # listes indentées sous leur clé


async def test_ws(hass: HomeAssistant, tmp_path: Path, hass_ws_client,
                  hass_read_only_access_token: str) -> None:
    _automations(hass)
    await _setup(hass, tmp_path)
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/overview"})
    reply = await ws.receive_json()
    assert [a["id"] for a in reply["result"]["automations"]] == ["111", "222", "333"]

    await ws.send_json_auto_id({"type": f"{DOMAIN}/automation_yaml", "config": CONFIG})
    reply = await ws.receive_json()
    assert reply["success"] and "Package Keeper" not in reply["result"]["text"]
    hass.config.components.add("package_keeper")
    await ws.send_json_auto_id({"type": f"{DOMAIN}/automation_yaml", "config": CONFIG})
    reply = await ws.receive_json()
    assert "Package Keeper" in reply["result"]["text"]
    # Rien n'est écrit dans le dossier de l'export
    assert not list(tmp_path.iterdir())

    user = await hass_ws_client(hass, hass_read_only_access_token)
    await user.send_json_auto_id({"type": f"{DOMAIN}/automation_yaml", "config": CONFIG})
    reply = await user.receive_json()
    assert reply["error"]["code"] == "unauthorized"


async def test_ws_errors(hass: HomeAssistant, tmp_path: Path, hass_ws_client,
                         monkeypatch: pytest.MonkeyPatch) -> None:
    entry = await _setup(hass, tmp_path)
    ws = await hass_ws_client(hass)

    def boom(*_args, **_kwargs):
        raise yaml.YAMLError("illisible")

    monkeypatch.setattr("custom_components.entity_brief.panel.automation_text", boom)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/automation_yaml", "config": CONFIG})
    reply = await ws.receive_json()
    assert reply["error"]["code"] == "invalid_config"
    await hass.config_entries.async_unload(entry.entry_id)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/automation_yaml", "config": CONFIG})
    reply = await ws.receive_json()
    assert reply["error"]["code"] == "not_loaded"
