"""Cohabitation avec Watchman (dummylabs/thewatchman).

Watchman parcourt les fichiers .yaml de /config et signale toute entité citée qui est
introuvable, indisponible ou inconnue. L'export cite des centaines d'entités, dont
beaucoup sont normalement « unknown » (boutons, scènes, tts…) : sans exception, il
pollue le rapport. On le signale par une réparation d'information, qui donne le motif à
ajouter dans les options de Watchman. Entity Brief ne modifie JAMAIS l'entrée de
Watchman (0.11.1, revue du catalogue) : c'est la configuration d'une autre intégration,
dont le format lui appartient. Elle se contente de la lire, pour retirer la réparation
quand l'export est couvert.
"""

from __future__ import annotations

from fnmatch import fnmatch
import os
from pathlib import Path

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .alerts import async_clear, async_raise
from .const import DOMAIN

WATCHMAN_DOMAIN = "watchman"
WATCHMAN_KEY = "ignored_files"


def issue_id(entry: ConfigEntry) -> str:
    return f"watchman_scans_export_{entry.entry_id}"


def _watchman_entry(hass: HomeAssistant) -> ConfigEntry | None:
    for entry in hass.config_entries.async_entries(WATCHMAN_DOMAIN):
        if entry.disabled_by is None and entry.state is not ConfigEntryState.SETUP_ERROR:
            return entry
    return None


def _read_ignored(entry: ConfigEntry) -> tuple[str, list[str], bool] | None:
    """(emplacement, motifs, stocké en texte) — None si format inconnu."""
    for location in ("data", "options"):
        container = getattr(entry, location)
        if WATCHMAN_KEY in container:
            value = container[WATCHMAN_KEY]
            if isinstance(value, list):
                return location, [str(v).strip() for v in value if str(v).strip()], False
            if isinstance(value, str):  # anciennes versions : "a.yaml, b.yaml"
                return location, [v.strip() for v in value.split(",") if v.strip()], True
            return None
    return "data", [], False  # clé absente : format actuel (0.8+)


def _is_covered(hass: HomeAssistant, path: Path, patterns: list[str]) -> bool:
    absolute = str(path)
    relative = os.path.relpath(absolute, hass.config.config_dir)
    return any(fnmatch(absolute, p) or fnmatch(relative, p) for p in patterns)


def export_pattern(path: Path) -> str:
    """Motif couvrant l'export complet ET les exports ciblés (entity_brief_*.yaml)."""
    return str(path.with_name(f"{path.stem}*{path.suffix}"))


def _inside_config(hass: HomeAssistant, path: Path) -> bool:
    # Comparaison de chemins seulement (abspath ne lit pas le disque : appelé sur la boucle).
    # Watchman analyse les fichiers sous /config par leur chemin, sans suivre les liens.
    config = os.path.abspath(hass.config.config_dir)
    return os.path.abspath(path).startswith(config + os.sep)


@callback
def async_check(hass: HomeAssistant, entry: ConfigEntry, path: Path) -> None:
    """Crée ou retire la réparation selon la situation actuelle."""
    watchman = _watchman_entry(hass)
    needed = False
    if watchman is not None and _inside_config(hass, path):
        current = _read_ignored(watchman)
        sample = path.with_name(f"{path.stem}_cible{path.suffix}")  # un export ciblé
        needed = current is None or not (
            _is_covered(hass, path, current[1]) and _is_covered(hass, sample, current[1])
        )

    if needed:
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id(entry),
            is_fixable=False,  # information : le geste se fait dans les options de Watchman
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="watchman_scans_export",
            translation_placeholders={"path": export_pattern(path)},
        )
        async_raise(hass, entry, "watchman", export_pattern(path))
    else:
        ir.async_delete_issue(hass, DOMAIN, issue_id(entry))
        async_clear(hass, entry, "watchman")
