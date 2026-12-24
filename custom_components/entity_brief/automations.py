"""Étape suivante d'un export par pièce (0.13.0) : les automatisations de la pièce.

Lecture seule, sans aucun fichier :
- la liste vient du registre des entités et de l'état public des automatisations ;
- la configuration d'une automatisation est lue par le panneau avec l'API de
  l'éditeur de Home Assistant, puis envoyée ici pour être mise en YAML avec des
  consignes pour l'IA. Le fichier se télécharge dans le navigateur.
Entity Brief ne modifie aucune automatisation, ni son entité (pièce comprise) :
il donne des liens, l'utilisateur agit lui-même.
"""

from __future__ import annotations

from typing import Any

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
import yaml

_HEADER = {
    "fr": [
        "Automatisation « {alias} » exportée par Entity Brief depuis l'éditeur de Home Assistant.",
        "Consignes pour l'IA :",
        "- Joignez-la avec l'inventaire de sa pièce (fichier d'Entity Brief) : n'utilisez que les",
        "  entity_id, device_id et area_id de cet inventaire.",
        "- Écrivez en syntaxe actuelle (triggers, conditions, actions, trigger:, action:),",
        "  sans !secret ni adresse IP en dur.",
    ],
    "en": [
        "Automation \"{alias}\" exported by Entity Brief from Home Assistant's editor.",
        "Instructions for the AI:",
        "- Attach it with the inventory of its area (Entity Brief file): only use the",
        "  entity_id, device_id and area_id of that inventory.",
        "- Write current syntax (triggers, conditions, actions, trigger:, action:),",
        "  with no !secret and no hard-coded IP address.",
    ],
}
# Package Keeper chargé : la correction revient sous forme de package
_WITH_PACKAGE_KEEPER = {
    "fr": [
        "- Rendez la correction sous forme de package complet (clé racine « automation: »),",
        "  avec un NOUVEL id. Dites à l'utilisateur de le coller dans Package Keeper",
        "  (« Nouveau package »), puis de supprimer l'ancienne automatisation dans l'éditeur.",
    ],
    "en": [
        "- Return the fix as a complete package (root key \"automation:\"), with a NEW id.",
        "  Tell the user to paste it into Package Keeper (\"New package\"), then to delete",
        "  the old automation in the editor.",
    ],
}
# Sinon : la correction se colle dans l'éditeur de cette automatisation
_WITHOUT = {
    "fr": [
        "- Rendez l'automatisation corrigée complète, avec le même id, à coller dans l'éditeur",
        "  de cette automatisation en mode YAML (menu ⋮ → Modifier en YAML).",
    ],
    "en": [
        "- Return the complete fixed automation, with the same id, to paste into this",
        "  automation's editor in YAML mode (⋮ menu → Edit in YAML).",
    ],
}


class _Dumper(yaml.SafeDumper):  # pylint: disable=too-many-ancestors
    """Listes indentées sous leur clé, comme dans les exemples de Home Assistant."""

    def increase_indent(self, flow: bool = False, indentless: bool = False) -> None:
        super().increase_indent(flow, False)


@callback
def editor_automations(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Automatisations qui ont un id (celles de l'éditeur, et celles d'un fichier YAML)."""
    items = []
    for entry in er.async_get(hass).entities.values():
        if entry.domain != "automation" or entry.platform != "automation" or not entry.unique_id:
            continue
        state = hass.states.get(entry.entity_id)
        name = (
            (state.attributes.get("friendly_name") if state else None)
            or entry.name
            or entry.original_name
            or entry.entity_id
        )
        items.append(
            {
                "entity_id": entry.entity_id,
                "id": str(entry.unique_id),
                "name": str(name),
                "area": entry.area_id,
                "unavailable": state is None or state.state == STATE_UNAVAILABLE,
            }
        )
    return sorted(items, key=lambda item: (not item["unavailable"], item["name"].lower()))


def automation_text(config: dict[str, Any], *, lang: str, package_keeper: bool) -> str:
    """YAML d'une automatisation, précédé des consignes pour l'IA (en commentaires)."""
    lang = "fr" if lang.startswith("fr") else "en"
    alias = str(config.get("alias") or config.get("id") or "?").replace("\n", " ")
    lines = [line.format(alias=alias) for line in _HEADER[lang]]
    lines += (_WITH_PACKAGE_KEEPER if package_keeper else _WITHOUT)[lang]
    body = yaml.dump(
        [config], Dumper=_Dumper, sort_keys=False, allow_unicode=True, default_flow_style=False
    )
    return "".join(f"# {line}\n" for line in lines) + body
