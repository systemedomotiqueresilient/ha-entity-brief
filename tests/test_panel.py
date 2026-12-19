"""0.10.0 : panneau latéral (générer, télécharger, copier), réservé aux administrateurs."""

from __future__ import annotations

from pathlib import Path
import re
from datetime import timedelta
import hashlib

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from homeassistant.components.frontend import DATA_PANELS
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from custom_components.entity_brief import hub_sdr, panel
from custom_components.entity_brief.const import CONF_OUTPUT_PATH, DOMAIN, VERSION
from custom_components.entity_brief.repairs import async_create_fix_flow

# hub_sdr 0.3.2 (ha-sdr 75eaf0b), empreintes de CHANGELOG_hub_sdr.md
HUB_FILES = {
    "hub_sdr/__init__.py": "fe543ccf6551fbc59540707a8b42008dababc542aa591b23ad686ba88632084e",
    "hub_sdr/www/hub-sdr-panel.js": "c0c4cf71517fd0751c3ab3a5ee0764a9c5d9765e203066bc43ad4aac4c2b6d57",
    "hub_sdr/www/companion.html": "34a03df7f14f3a1c7012d75d4c8a8857b5bda600e9a925ba615c0478b2f92c8f",
    "hub_sdr/www/qrcode-generator.mjs": "ea91d7118a5395289170da848b7c6758b996163bfbccf312591ab65a4911b7c0",
    "hub_sdr/www/grouping_fr.svg": "74a5ad2ea72f034fab66413fbbc14d3c2fa5b440c8b547b45f6f84e7e2e1b121",
    "hub_sdr/www/grouping_en.svg": "7fbb14efa8b897d9a44223e24ed16af3aa63292776762a6c958fafb42ab2e4ac",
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


async def test_generate_download_and_list(
    hass: HomeAssistant, tmp_path: Path, hass_ws_client, hass_client
) -> None:
    ar.async_get(hass).async_create("Salon")
    await _setup(hass, tmp_path)
    ws = await hass_ws_client(hass)

    await ws.send_json_auto_id({"type": f"{DOMAIN}/overview"})
    reply = await ws.receive_json()
    assert reply["success"], reply
    overview = reply["result"]
    assert overview["version"] == VERSION and overview["files"] == []
    assert [a["name"] for a in overview["choices"]["areas"]] == ["Salon"]

    await ws.send_json_auto_id({"type": f"{DOMAIN}/generate"})
    result = (await ws.receive_json())["result"]
    assert result["name"] == "entity_brief.yaml" and result["size_bytes"] > 0
    assert result["broken_packages"] == {}
    assert "authSig=" in result["url"]

    salon = overview["choices"]["areas"][0]["id"]
    await ws.send_json_auto_id({"type": f"{DOMAIN}/generate", "areas": [salon]})
    scoped = (await ws.receive_json())["result"]
    assert scoped["name"] == f"entity_brief_{salon}.yaml"

    await ws.send_json_auto_id({"type": f"{DOMAIN}/generate", "areas": ["inconnue"]})
    reply = await ws.receive_json()
    assert not reply["success"] and reply["error"]["code"] == "export_failed"

    await ws.send_json_auto_id({"type": f"{DOMAIN}/overview"})
    files = (await ws.receive_json())["result"]["files"]
    assert [f["name"] for f in files] == [
        "entity_brief.yaml",
        "entity_brief_integrations.yaml",
        f"entity_brief_{salon}.yaml",
    ]

    client = await hass_client()
    response = await client.get(result["url"])
    assert response.status == 200
    assert "attachment" in response.headers["Content-Disposition"]
    text = await response.text()
    assert text == (tmp_path / "entity_brief.yaml").read_text(encoding="utf-8")


async def test_only_export_files_are_served(
    hass: HomeAssistant, tmp_path: Path, hass_client
) -> None:
    await _setup(hass, tmp_path)
    (tmp_path / "secrets.yaml").write_text("mot_de_passe: x\n", encoding="utf-8")
    (tmp_path / "entity_brief.yaml").write_text("a: 1\n", encoding="utf-8")
    (tmp_path / "entity_brief_lien.yaml").symlink_to(tmp_path / "secrets.yaml")
    client = await hass_client()
    for name in (
        "secrets.yaml",
        "entity_brief_lien.yaml",
        "..%2Fsecrets.yaml",
        "entity_brief.yaml.bak",
    ):
        response = await client.get(f"{panel.DOWNLOAD_URL}/{name}")
        assert response.status in (400, 404), name  # refusé (HA filtre déjà ..)
    assert (await client.get(f"{panel.DOWNLOAD_URL}/entity_brief.yaml")).status == 200


async def test_non_admin_refused(
    hass: HomeAssistant,
    tmp_path: Path,
    hass_ws_client,
    hass_client,
    hass_read_only_access_token: str,
) -> None:
    await _setup(hass, tmp_path)
    (tmp_path / "entity_brief.yaml").write_text("a: 1\n", encoding="utf-8")
    ws = await hass_ws_client(hass, hass_read_only_access_token)
    for kind in ("overview", "generate"):
        await ws.send_json_auto_id({"type": f"{DOMAIN}/{kind}"})
        reply = await ws.receive_json()
        assert not reply["success"] and reply["error"]["code"] == "unauthorized"
    client = await hass_client(hass_read_only_access_token)
    response = await client.get(f"{panel.DOWNLOAD_URL}/entity_brief.yaml")
    assert response.status == 403


async def test_brick_registered(hass: HomeAssistant, tmp_path: Path) -> None:
    """0.10.1 : la page est posée par le Hub SDR, plus par panel_custom."""
    hass.config.components.add("frontend")
    assert await async_setup_component(hass, "http", {})
    entry = await _setup(hass, tmp_path)
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=hub_sdr.APPLY_DELAY + 1))
    await hass.async_block_till_done()
    brick = hass.data[hub_sdr.DATA_KEY]["bricks"][DOMAIN]
    assert brick["legacy_url"] == "entity-brief"
    assert brick["admin_only"] is True and brick["config_panel"] is False
    assert brick["module_url"].endswith(f"entity-brief-panel.js?v={VERSION}")
    # Compléments (socle 0.2.x) : Package Keeper, jamais requis
    assert [c["id"] for c in brick["complements"]] == ["package_keeper"]
    assert brick["complements"][0]["repository"] == "systemedomotiqueresilient/ha-package-keeper"
    assert not brick["complements"][0]["required"]
    assert brick["substack_url"] == "https://www.systemedomotiqueresilient.fr/integrations/entity-brief/"
    # Hors catalogue (2026-12-08) : présenté franchement, dans les deux langues
    description = brick["complements"][0]["description"]
    assert "hors catalogue" in description["fr"] and "not in the catalog" in description["en"]
    panel_entry = hass.data[DATA_PANELS]["entity-brief"]
    assert panel_entry.sidebar_title == "Entity Brief" and panel_entry.require_admin
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


def test_hub_copy_identical() -> None:
    root = Path(__file__).parents[1] / "custom_components" / DOMAIN
    assert hub_sdr.HUB_CORE_VERSION == "0.3.2"
    for name, digest in HUB_FILES.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name


async def test_hub_status(hass: HomeAssistant, tmp_path: Path, hass_ws_client) -> None:
    await _setup(hass, tmp_path)
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/hub_status"})
    assert (await ws.receive_json())["result"]["state"] == "todo"
    await hass.services.async_call(DOMAIN, "export", {}, blocking=True)
    await ws.send_json_auto_id({"type": f"{DOMAIN}/hub_status"})
    result = (await ws.receive_json())["result"]
    assert result["state"] == "ok" and ("Ko" in result["text"] or "KB" in result["text"])


def test_hub_status_texts() -> None:
    files = [{"name": "entity_brief.yaml", "size": 4096}]
    last = {"broken_packages": {"chauffage": ["sensor.x"]}}
    assert panel.hub_status([], "entity_brief.yaml", None, "fr")["state"] == "todo"
    assert panel.hub_status(files, "entity_brief.yaml", None, "fr") == {
        "state": "ok",
        "text": "Dernier inventaire : 4 Ko",
    }
    warn = panel.hub_status(files, "entity_brief.yaml", last, "en")
    assert warn["state"] == "warning" and "1 broken" in warn["text"]


async def test_repairs_only_hub_flow(hass: HomeAssistant) -> None:
    """0.11.1 : plus de flow Watchman (Entity Brief n'écrit jamais chez Watchman)."""
    flow = await async_create_fix_flow(hass, "watchman_x", None)
    assert type(flow).__name__ == "ConfirmRepairFlow"


def test_panel_version_matches() -> None:
    js = (
        Path(__file__).parents[1]
        / "custom_components"
        / DOMAIN
        / "frontend"
        / "entity-brief-panel.js"
    ).read_text(encoding="utf-8")
    assert re.search(r'const PANEL_VERSION = "([^"]+)";', js).group(1) == VERSION
    # Jamais de HTML construit en texte (leçon de la revue du catalogue, 2026-12-18) ;
    # pas de rechargement de la page sans geste de l'utilisateur.
    for forbidden in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write",
                      "location.reload", "sessionStorage"):
        assert forbidden not in js, forbidden
