"""Lancement d'un export (bouton, action) avec alerte en cas d'échec."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError

from .alerts import async_clear, async_raise, reason_text
from .const import DATA_LAST_RESULT
from .exporter import (
    async_export,
    destination_problem,
    export_options,
    resolve_output_path,
    scoped_path,
)
from .integrations import async_build_integrations, dump_integrations, integrations_path
from .watchman import async_check as async_check_watchman

ALERT_EXPORT = "export"


async def async_run_export(
    hass: HomeAssistant,
    entry: ConfigEntry,
    scope: dict[str, Any] | None = None,
    write: bool = True,
) -> dict[str, Any]:
    """Exporte ; un échec est signalé (notification + téléphone) au lieu de passer inaperçu.

    Indispensable quand l'export est lancé par une automatisation : personne ne voit
    l'erreur, et l'IA travaillerait sur un inventaire périmé.
    """
    main_path = resolve_output_path(hass, entry)
    path = scoped_path(main_path, scope) if scope else main_path
    if not write:  # rien d'écrit sur le disque : ni vérification de dossier, ni Watchman
        return await async_export(hass, path, export_options(entry), scope, write=False)
    problem = await hass.async_add_executor_job(destination_problem, hass, path)
    if problem:
        error = reason_text(hass, *problem)
        async_raise(hass, entry, ALERT_EXPORT, str(path), error=error)
        raise HomeAssistantError(f"Export impossible vers {path} : {error}")
    try:
        result = await async_export(hass, path, export_options(entry), scope)
    except HomeAssistantError as err:
        cause = err.__cause__ or err
        async_raise(hass, entry, ALERT_EXPORT, str(path), error=str(cause))
        raise
    if not scope:
        # Inventaire complet : le fichier des intégrations est réécrit avec lui (0.12.0)
        try:
            extra = await async_write_integrations(hass, entry)
        except HomeAssistantError as err:
            cause = err.__cause__ or err
            async_raise(hass, entry, ALERT_EXPORT, str(path), error=str(cause))
            raise
        result = {
            **result,
            "integrations_path": extra["path"],
            "integrations": extra["integrations"],
        }
    async_clear(hass, entry, ALERT_EXPORT)
    hass.data[DATA_LAST_RESULT] = result
    async_check_watchman(hass, entry, main_path)  # le motif couvre aussi les exports ciblés
    return result


async def async_check_destination(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Au démarrage : prévenir tout de suite si le dossier de sortie a disparu
    (ex. configuration restaurée sur une installation sans /share)."""
    path = resolve_output_path(hass, entry)
    problem = await hass.async_add_executor_job(destination_problem, hass, path)
    if problem:
        async_raise(hass, entry, ALERT_EXPORT, str(path), error=reason_text(hass, *problem))


@callback
def async_forget_export_alert(hass: HomeAssistant, entry: ConfigEntry) -> None:
    async_clear(hass, entry, ALERT_EXPORT)


async def async_write_integrations(
    hass: HomeAssistant,
    entry: ConfigEntry,
    domains: list[str] | None = None,
    write: bool = True,
) -> dict[str, Any]:
    """Fichier des intégrations, complet ou ciblé (0.12.0), à côté de l'inventaire."""
    from homeassistant.loader import async_get_integration

    from .const import DOMAIN

    version = str((await async_get_integration(hass, DOMAIN)).version)
    data = await async_build_integrations(hass, export_options(entry), domains, version)
    content = dump_integrations(data)
    count = data["meta"]["counts"]["integrations"]
    if not write:
        return {"yaml": content, "size_bytes": len(content.encode("utf-8")), "integrations": count}
    path = integrations_path(resolve_output_path(hass, entry), domains)
    problem = await hass.async_add_executor_job(destination_problem, hass, path)
    if problem:
        raise HomeAssistantError(f"Export impossible vers {path} : {reason_text(hass, *problem)}")

    def _write() -> int:
        from homeassistant.util.file import write_utf8_file_atomic

        path.parent.mkdir(parents=True, exist_ok=True)
        write_utf8_file_atomic(str(path), content)
        return len(content.encode("utf-8"))

    try:
        size = await hass.async_add_executor_job(_write)
    except OSError as err:
        raise HomeAssistantError(f"Impossible d'écrire {path} : {err}") from err
    return {"path": str(path), "size_bytes": size, "integrations": count}
