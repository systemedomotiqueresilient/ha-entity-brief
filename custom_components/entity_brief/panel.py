"""Panneau latéral (0.10.0) : générer, télécharger et copier l'inventaire.

Pour tout le monde, y compris sans Samba : le fichier se télécharge depuis le
navigateur (ou l'application Companion) et se copie dans le presse-papiers.

Sécurité :
- panneau enregistré avec require_admin, commandes WebSocket require_admin ;
- téléchargement par une adresse SIGNÉE (async_sign_path), valable quelques
  minutes et liée à la session de l'administrateur ; la vue vérifie encore que
  l'utilisateur est administrateur ;
- seuls les fichiers produits par Entity Brief sont servis :
  <nom de l'export>[_cible].yaml, dans le dossier de l'export, sans lien
  symbolique ni sous-dossier.
"""

from __future__ import annotations

from datetime import timedelta
from http import HTTPStatus
import logging
from pathlib import Path
import re
from typing import Any

from aiohttp import web
from homeassistant.components import websocket_api
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.components.http.auth import async_sign_path
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    area_registry as ar,
    entity_registry as er,
    floor_registry as fr,
    label_registry as lr,
)
import voluptuous as vol
import yaml

from . import hub_sdr
from .automations import automation_text, editor_automations
from .const import DATA_LAST_RESULT, DOMAIN, VERSION
from .exporter import export_options, resolve_output_path
from .integrations import async_known_domains
from .runner import async_run_export, async_write_integrations

_LOGGER = logging.getLogger(__name__)

PANEL_URL_PATH = "entity-brief"
PANEL_ICON = "mdi:clipboard-list-outline"
# Fiche de l'intégration sur le site SDR (décision de Mathieu du 2026-12-14). La clé du
# descripteur reste « substack_url » jusqu'au renommage prévu dans hub_sdr 0.4.0.
FICHE_URL = "https://www.systemedomotiqueresilient.fr/integrations/entity-brief/"
PANEL_ELEMENT = "entity-brief-panel"
FRONTEND_URL = "/entity_brief_static"
DOWNLOAD_URL = "/api/entity_brief/download"
LINK_LIFETIME = timedelta(minutes=5)
_SCOPE_KEYS = ("areas", "floors", "labels", "domains")


def _entry(hass: HomeAssistant) -> ConfigEntry | None:
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED:
            return entry
    return None


def export_files(main: Path) -> list[Path]:
    """Fichiers d'export présents : le principal et les exports ciblés (executor)."""
    folder = main.parent
    if not folder.is_dir():
        return []
    pattern = re.compile(rf"^{re.escape(main.stem)}(_[a-z0-9_]+)?{re.escape(main.suffix)}$")
    return sorted(
        path
        for path in folder.iterdir()
        if pattern.match(path.name) and path.is_file() and not path.is_symlink()
    )


def _describe(files: list[Path]) -> list[dict[str, Any]]:
    result = []
    for path in files:
        stat = path.stat()
        result.append({"name": path.name, "size": stat.st_size, "modified": stat.st_mtime})
    return result


@callback
def _signed(hass: HomeAssistant, connection: websocket_api.ActiveConnection, name: str) -> str:
    return async_sign_path(
        hass,
        f"{DOWNLOAD_URL}/{name}",
        LINK_LIFETIME,
        refresh_token_id=connection.refresh_token_id,
    )


@callback
def _choices(hass: HomeAssistant) -> dict[str, list[dict[str, str]]]:
    """Cibles possibles pour un export ciblé : id technique et nom lisible."""
    domains = sorted({entry.domain for entry in er.async_get(hass).entities.values()})
    return {
        "floors": sorted(
            ({"id": f.floor_id, "name": f.name} for f in fr.async_get(hass).async_list_floors()),
            key=lambda item: item["name"].lower(),
        ),
        "areas": sorted(
            ({"id": a.id, "name": a.name} for a in ar.async_get(hass).async_list_areas()),
            key=lambda item: item["name"].lower(),
        ),
        "labels": sorted(
            (
                {"id": lab.label_id, "name": lab.name}
                for lab in lr.async_get(hass).async_list_labels()
            ),
            key=lambda item: item["name"].lower(),
        ),
        "domains": [{"id": d, "name": d} for d in domains],
    }


async def _integration_choices(hass: HomeAssistant, entry: ConfigEntry) -> list[dict[str, str]]:
    """Intégrations décrites dans le fichier des intégrations (0.12.0), pour l'export ciblé."""
    from homeassistant.loader import async_get_integrations

    domains = await async_known_domains(hass, export_options(entry))
    found = await async_get_integrations(hass, domains)
    items = []
    for domain in domains:
        integration = found.get(domain)
        name = integration.name if hasattr(integration, "name") else domain
        items.append({"id": domain, "name": f"{name} ({domain})"})
    return sorted(items, key=lambda item: item["name"].lower())


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/overview"})
@websocket_api.async_response
async def ws_overview(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "Entity Brief n'est pas chargé")
        return
    main = resolve_output_path(hass, entry)
    files = await hass.async_add_executor_job(lambda: _describe(export_files(main)))
    for item in files:
        item["url"] = _signed(hass, connection, item["name"])
    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "output_path": str(main),
            "files": files,
            "choices": {
                **_choices(hass),
                "integrations": await _integration_choices(hass, entry),
            },
            "package_keeper": "package_keeper" in hass.config.components,
            # Étape suivante d'un export par pièce, automatisations sans pièce (0.13.0)
            "automations": editor_automations(hass),
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/automation_yaml", vol.Required("config"): dict}
)
@websocket_api.async_response
async def ws_automation_yaml(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """YAML d'une automatisation avec les consignes pour l'IA (0.13.0). Le panneau a lu sa
    configuration par l'API de l'éditeur de HA ; rien n'est lu ni écrit sur le disque."""
    if _entry(hass) is None:
        connection.send_error(msg["id"], "not_loaded", "Entity Brief n'est pas chargé")
        return
    try:
        text = await hass.async_add_executor_job(
            lambda: automation_text(
                msg["config"],
                lang=hass.config.language or "en",
                package_keeper="package_keeper" in hass.config.components,
            )
        )
    except yaml.YAMLError as err:
        connection.send_error(msg["id"], "invalid_config", str(err))
        return
    connection.send_result(msg["id"], {"text": text})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/generate",
        **{vol.Optional(key): [str] for key in _SCOPE_KEYS},
    }
)
@websocket_api.async_response
async def ws_generate(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    # Import ici : évite une boucle d'import avec __init__ (qui enregistre ce module)
    from . import _check_scope

    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "Entity Brief n'est pas chargé")
        return
    scope = {key: msg[key] for key in _SCOPE_KEYS if msg.get(key)}
    try:
        _check_scope(hass, scope)
        result = await async_run_export(hass, entry, scope or None)
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "export_failed", str(err))
        return
    name = Path(result["path"]).name
    connection.send_result(
        msg["id"], {**result, "name": name, "url": _signed(hass, connection, name)}
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/generate_integrations",
        vol.Optional("integrations"): [str],
    }
)
@websocket_api.async_response
async def ws_generate_integrations(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Fichier des intégrations (0.12.0) : toutes, ou seulement celles choisies."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "Entity Brief n'est pas chargé")
        return
    wanted = sorted(set(msg.get("integrations") or ()))
    known = await async_known_domains(hass, export_options(entry))
    unknown = sorted(set(wanted) - set(known))
    if unknown:
        connection.send_error(msg["id"], "unknown_integration", ", ".join(unknown))
        return
    try:
        result = await async_write_integrations(hass, entry, wanted or None)
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "export_failed", str(err))
        return
    name = Path(result["path"]).name
    connection.send_result(
        msg["id"], {**result, "name": name, "url": _signed(hass, connection, name)}
    )


class DownloadView(HomeAssistantView):
    """Sert un fichier d'export, aux administrateurs, par une adresse signée."""

    url = DOWNLOAD_URL + "/{name}"
    name = f"api:{DOMAIN}:download"
    requires_auth = True

    async def get(self, request: web.Request, name: str) -> web.StreamResponse:
        hass: HomeAssistant = request.app["hass"]
        user = request.get("hass_user")
        if user is None or not user.is_admin:
            return web.Response(status=HTTPStatus.FORBIDDEN)
        entry = _entry(hass)
        if entry is None:
            return web.Response(status=HTTPStatus.NOT_FOUND)
        main = resolve_output_path(hass, entry)
        files = await hass.async_add_executor_job(export_files, main)
        path = next((p for p in files if p.name == name), None)
        if path is None:
            return web.Response(status=HTTPStatus.NOT_FOUND)
        return web.FileResponse(
            path,
            headers={
                "Content-Type": "text/yaml; charset=utf-8",
                "Content-Disposition": f'attachment; filename="{path.name}"',
                "Cache-Control": "no-store",
            },
        )


@callback
def async_register_api(hass: HomeAssistant) -> None:
    """Commandes WebSocket et vue de téléchargement (une seule fois)."""
    websocket_api.async_register_command(hass, ws_overview)
    websocket_api.async_register_command(hass, ws_generate)
    websocket_api.async_register_command(hass, ws_generate_integrations)
    websocket_api.async_register_command(hass, ws_hub_status)
    websocket_api.async_register_command(hass, ws_automation_yaml)
    hass.http.register_view(DownloadView())


_STATUS_TEXTS = {
    "fr": {
        "none": "Aucun inventaire généré pour l'instant",
        "last": "Dernier inventaire : {size} Ko",
        "broken": "{n} package(s) cassé(s) : à signaler à votre IA",
    },
    "en": {
        "none": "No inventory generated yet",
        "last": "Last inventory: {size} KB",
        "broken": "{n} broken package(s): tell your AI",
    },
}


def hub_status(
    files: list[dict[str, Any]], main_name: str, last: dict[str, Any] | None, lang: str
) -> dict:
    """État affiché sur la carte d'Entity Brief dans le Hub SDR."""
    texts = _STATUS_TEXTS[lang]
    main = next((f for f in files if f["name"] == main_name), None)
    if not files:
        return {"state": "todo", "text": texts["none"]}
    newest = main or files[0]
    text = texts["last"].format(size=max(1, round(newest["size"] / 1024)))
    broken = len((last or {}).get("broken_packages") or {})
    if broken:
        return {"state": "warning", "text": f"{text} · {texts['broken'].format(n=broken)}"}
    return {"state": "ok", "text": text}


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/hub_status"})
@websocket_api.async_response
async def ws_hub_status(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    lang = "fr" if (hass.config.language or "").startswith("fr") else "en"
    entry = _entry(hass)
    files: list[dict[str, Any]] = []
    main_name = ""
    if entry is not None:
        main = resolve_output_path(hass, entry)
        main_name = main.name
        files = await hass.async_add_executor_job(lambda: _describe(export_files(main)))
    last = hass.data.get(DATA_LAST_RESULT)
    connection.send_result(msg["id"], hub_status(files, main_name, last, lang))


async def async_join_hub(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Page d'Entity Brief, posée par le Hub SDR (0.10.1).

    Seule intégration SDR installée : entrée de menu « Entity Brief », comme
    en 0.10.0. Avec d'autres : regroupement dans « Hub SDR » après accord de
    l'occupant (réparation). L'adresse /entity-brief reste valable.
    """
    if "frontend" not in hass.config.components:
        _LOGGER.info("Interface web absente : page Entity Brief non ajoutée")
        return
    if not hass.data.get(f"{DOMAIN}_static"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(FRONTEND_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        hass.data[f"{DOMAIN}_static"] = True
    await hub_sdr.async_register_brick(
        hass,
        entry,
        {
            "domain": DOMAIN,
            "title": "Entity Brief",
            "icon": PANEL_ICON,
            "legacy_url": PANEL_URL_PATH,
            "element": PANEL_ELEMENT,
            "module_url": f"{FRONTEND_URL}/entity-brief-panel.js?v={VERSION}",
            "admin_only": True,
            "config_panel": False,  # Entity Brief a un options flow
            "sections": [],
            "status_command": f"{DOMAIN}/hub_status",
            "api": "entity_brief_api v1",
            "substack_url": FICHE_URL,
            # Page « Compléments » du Hub SDR (socle 0.2.0). L'application Companion
            # (téléphone admin) est proposée par le hub lui-même, pas par chaque brique.
            "complements": [
                {
                    "id": "package_keeper",
                    "section": {
                        "fr": "Appliquer les propositions de l'IA",
                        "en": "Apply the AI's proposals",
                    },
                    "name": "Package Keeper",
                    "description": {
                        "fr": "Enregistre les packages YAML proposés par l'IA depuis un panneau, "
                        "avec l'avis d'Entity Brief, un contrôle de configuration et un retour "
                        "arrière automatique. Entity Brief reste en lecture seule. "
                        "Dépôt personnalisé, hors catalogue : il écrit des fichiers YAML dans "
                        "votre dossier packages.",
                        "en": "Saves the YAML packages proposed by the AI from a panel, with "
                        "Entity Brief's advice, a configuration check and automatic rollback. "
                        "Entity Brief stays read-only. "
                        "Custom repository, not in the catalog: it writes YAML files in your "
                        "packages folder.",
                    },
                    "required": False,
                    "domain": "package_keeper",
                    "repository": "systemedomotiqueresilient/ha-package-keeper",
                },
            ],
            "version": VERSION,
        },
    )
