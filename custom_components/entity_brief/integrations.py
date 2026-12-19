"""Fichier des intégrations (0.12.0) : une fiche d'identité par intégration installée.

But : qu'une IA sache exactement quelle intégration est installée, à quelle version, et
où lire son code, sans recherche web qui la ferait confondre deux intégrations aux noms
proches. Utile aussi au développement : la fiche dit si une intégration est configurée,
ce qui sert par exemple à la page « Compléments » du Hub SDR.

Ce que contient une fiche (et rien d'autre) :
- l'identité tirée du manifest uniquement : nom, version, native ou personnalisée, type,
  classe IoT, documentation, suivi des bugs, auteurs ;
- l'adresse du code : pour une intégration native, son dossier dans home-assistant/core à
  la version installée de HA ; pour une personnalisée, le dépôt GitHub déduit du manifest ;
- la mise en place : par l'interface (entrées, titre masqué comme dans l'inventaire, état),
  en YAML, ou installée sans être configurée ;
- les actions qu'elle propose, avec leurs champs (obligatoires à part) ;
- les réparations ouvertes ;
- le nombre d'entités actives (elles sont déjà dans l'inventaire) et la liste complète des
  entités désactivées, avec la raison.

JAMAIS : les options ni les données des entrées de configuration (jetons, mots de passe,
adresses), ni aucun état.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
import logging
from pathlib import Path
import re
from typing import Any

from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.helpers.service import async_get_all_descriptions
from homeassistant.loader import (
    Integration,
    IntegrationNotFound,
    async_get_custom_components,
    async_get_integration,
)
from homeassistant.util import dt as dt_util, slugify
import yaml

from .const import (
    CONF_EXCLUDED_INTEGRATIONS,
    CONF_REDACT_EMAILS,
    DEFAULT_REDACT_EMAILS,
)

_LOGGER = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
GITHUB_RE = re.compile(r"^https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?(?:/|$)")
CORE_TREE = (
    "https://github.com/home-assistant/core/tree/{version}/homeassistant/components/{domain}"
)

# Domaines techniques chargés par HA lui-même : pas des intégrations que l'occupant a
# installées ou configurées. Ils restent listés s'ils ont une entrée ou des entités.
_SKIP_TYPES = ("entity", "system")

HEADER = """\
# Intégrations Home Assistant — fichier compagnon de l'inventaire, généré par Entity Brief.
# Une fiche d'identité par intégration installée. Aucun état, aucune option ni donnée
# de configuration (ni jeton, ni mot de passe, ni adresse).
#
# Règles de lecture :
#  - "index" donne la ligne où commence chaque fiche ; chaque fiche se termine par la ligne
#    de l'index. Pour une seule intégration, lis l'index puis seulement sa fiche.
#  - source: core = fournie avec Home Assistant ; son code est à "code" (dossier du dépôt
#    home-assistant/core à la version installée de HA). source: custom = intégration
#    personnalisée (Marketplace, HACS ou copie manuelle) ; "repository" est déduit de son
#    manifest. Pour savoir comment elle fonctionne, lis CE code, à CETTE version : ne te fie
#    pas à une recherche par nom, deux intégrations peuvent porter des noms proches.
#  - setup: ui = configurée par l'interface (voir "entries") ; yaml = chargée par
#    configuration.yaml ou un package (y compris comme plateforme : "sensor: - platform:") ;
#    installed = présente mais pas chargée (non configurée, ou configuration en échec).
#  - entries[].state : loaded = fonctionne ; setup_retry, setup_error, not_loaded… = en panne
#    ou arrêtée (à signaler). disabled_by = entrée désactivée.
#  - actions = actions qu'elle propose ("action: <domaine>.<action>"), champs obligatoires
#    dans "required". Ce sont les SEULES actions de ce domaine qui existent ici.
#  - entities.active = nombre d'entités actives (elles sont dans l'inventaire principal) ;
#    entities.disabled = entités DÉSACTIVÉES, absentes de l'inventaire : by: user ou
#    integration = l'occupant peut l'activer (Paramètres → Entités) si ta solution en a
#    besoin ; propose-le plutôt que de chercher un contournement.
#  - repairs = réparations ouvertes pour cette intégration (Paramètres → Système → Réparations) ;
#    "key" = type de la réparation quand l'identifiant seul ne le dit pas.
#  - meta.scope présent = fichier PARTIEL, limité aux intégrations demandées.
#  - meta.excluded = nombre d'intégrations écartées par l'occupant (filtres d'Entity Brief).

"""


def integrations_path(main: Path, domains: Iterable[str] | None = None) -> Path:
    """entity_brief.yaml → entity_brief_integrations.yaml (ou …_integrations_<cible>.yaml)."""
    suffix = "_integrations"
    if domains:
        suffix += "_" + (slugify("_".join(domains))[:60].strip("_") or "cible")
    return main.with_name(f"{main.stem}{suffix}{main.suffix}")


def _repository(manifest: Mapping[str, Any]) -> str | None:
    """Dépôt GitHub déduit du manifest (suivi des bugs, puis documentation)."""
    for key in ("issue_tracker", "documentation"):
        match = GITHUB_RE.match(str(manifest.get(key) or ""))
        if match:
            return f"https://github.com/{match.group(1)}/{match.group(2)}"
    return None


def _clean(value: Any) -> Any:
    """Retire les vides pour un fichier compact."""
    if isinstance(value, dict):
        out = {k: _clean(v) for k, v in value.items()}
        return {k: v for k, v in out.items() if v not in (None, [], {}, "")}
    if isinstance(value, list):
        return [_clean(v) for v in value]
    return value


async def async_known_domains(
    hass: HomeAssistant, options: Mapping[str, Any] | None = None
) -> list[str]:
    """Intégrations à décrire : configurées, qui ont des entités, ou personnalisées installées."""
    excluded = set((options or {}).get(CONF_EXCLUDED_INTEGRATIONS) or ())
    domains = {entry.domain for entry in hass.config_entries.async_entries()}
    domains |= {entry.platform for entry in er.async_get(hass).entities.values()}
    domains |= set(await async_get_custom_components(hass))
    # all_components : aussi les intégrations chargées seulement comme plateforme
    # YAML (ex. « sensor: - platform: command_line »).
    domains |= set(hass.config.all_components)
    return sorted(domains - excluded)


async def _integration(hass: HomeAssistant, domain: str) -> Integration | None:
    try:
        return await async_get_integration(hass, domain)
    except IntegrationNotFound:
        return None


def _issue(issue: ir.IssueEntry) -> dict[str, Any]:
    """Résumé d'une réparation : identifiant, gravité, et sa clé de traduction
    quand l'identifiant seul ne dit rien (ex. empreinte du Supervisor)."""
    out: dict[str, Any] = {"id": issue.issue_id}
    if (severity := getattr(issue.severity, "value", None)) is not None:
        out["severity"] = severity
    if issue.translation_key and issue.translation_key != issue.issue_id:
        out["key"] = issue.translation_key
    return out


async def async_build_integrations(
    hass: HomeAssistant,
    options: Mapping[str, Any] | None = None,
    domains: Iterable[str] | None = None,
    version: str = "",
) -> dict[str, Any]:
    """Construit le contenu du fichier (dict) ; domains = export ciblé."""
    options = options or {}
    redact = options.get(CONF_REDACT_EMAILS, DEFAULT_REDACT_EMAILS)
    excluded = set(options.get(CONF_EXCLUDED_INTEGRATIONS) or ())

    def text(value: str | None) -> str | None:
        if value is None:
            return None
        return EMAIL_RE.sub("[email]", value) if redact else value

    known = await async_known_domains(hass, options)
    wanted = sorted(set(domains)) if domains else known
    entries_by_domain: dict[str, list] = {}
    for entry in hass.config_entries.async_entries():
        entries_by_domain.setdefault(entry.domain, []).append(entry)
    entities_by_domain: dict[str, list[er.RegistryEntry]] = {}
    for reg in er.async_get(hass).entities.values():
        entities_by_domain.setdefault(reg.platform, []).append(reg)
    devices_by_entry: dict[str, int] = {}
    for device in dr.async_get(hass).devices.values():
        for entry_id in device.config_entries:
            devices_by_entry[entry_id] = devices_by_entry.get(entry_id, 0) + 1
    issues: dict[str, list[dict[str, Any]]] = {}
    for issue in ir.async_get(hass).issues.values():
        if issue.active and issue.dismissed_version is None:
            issues.setdefault(issue.issue_domain or issue.domain, []).append(
                _issue(issue)
            )
    try:
        descriptions = await async_get_all_descriptions(hass)
    except Exception as err:  # noqa: BLE001 - une description illisible ne bloque pas l'export
        _LOGGER.debug("Descriptions des actions indisponibles : %s", err)
        descriptions = {}

    fiches: dict[str, dict[str, Any]] = {}
    for domain in wanted:
        integration = await _integration(hass, domain)
        entries = entries_by_domain.get(domain, [])
        entities = entities_by_domain.get(domain, [])
        loaded = domain in hass.config.all_components
        if integration is None:
            fiches[domain] = {"source": "missing", "note": "manifest introuvable (supprimée ?)"}
            continue
        manifest = integration.manifest
        if (
            not domains
            and integration.is_built_in
            and integration.integration_type in _SKIP_TYPES
            and not entries
            and not entities
        ):
            continue
        fiche: dict[str, Any] = {
            "name": manifest.get("name"),
            "source": "core" if integration.is_built_in else "custom",
            "version": HA_VERSION if integration.is_built_in else str(integration.version),
            "type": integration.integration_type,
            "iot_class": integration.iot_class,
            "setup": "ui" if entries else ("yaml" if loaded else "installed"),
        }
        if integration.is_built_in:
            fiche["code"] = CORE_TREE.format(version=HA_VERSION, domain=domain)
            fiche["quality_scale"] = integration.quality_scale
        else:
            repository = _repository(manifest)
            fiche["repository"] = repository
            if repository:
                fiche["code"] = f"{repository} (dossier custom_components/{domain})"
            # overwrites_built_in vérifie sur le disque l'existence du dossier du cœur
            if await hass.async_add_executor_job(lambda i=integration: i.overwrites_built_in):
                fiche["overrides_core"] = True
        fiche["documentation"] = integration.documentation
        fiche["issue_tracker"] = integration.issue_tracker
        fiche["codeowners"] = list(manifest.get("codeowners") or [])
        fiche["entries"] = [
            {
                "title": text(entry.title),
                "state": entry.state.value,
                "disabled_by": getattr(entry.disabled_by, "value", entry.disabled_by),
                "devices": devices_by_entry.get(entry.entry_id),
            }
            for entry in entries
        ]
        actions: dict[str, Any] = {}
        for service in sorted(hass.services.async_services_for_domain(domain)):
            fields = (descriptions.get(domain, {}).get(service) or {}).get("fields") or {}
            flat: dict[str, Any] = {}
            for key, value in fields.items():  # sections de champs (2024.x) : à plat
                if isinstance(value, dict) and "fields" in value:
                    flat.update(value["fields"])
                else:
                    flat[key] = value
            # str() : les clés lues par le chargeur YAML de HA sont des sous-classes de str
            actions[str(service)] = {
                "fields": sorted(str(k) for k in flat),
                "required": sorted(str(k) for k, v in flat.items() if (v or {}).get("required")),
            }
        fiche["repairs"] = issues.get(domain, [])
        active = [e for e in entities if e.disabled_by is None]
        fiche["entities"] = {
            "active": len(active) or None,
            "disabled": [
                {"id": e.entity_id, "by": getattr(e.disabled_by, "value", e.disabled_by)}
                for e in sorted(entities, key=lambda e: e.entity_id)
                if e.disabled_by is not None
            ],
        }
        cleaned = _clean(fiche)
        if actions:
            # Après le nettoyage : une action sans champ connu reste listée (« export: {} »).
            # Placées avant les réparations et les entités, pour la lecture.
            tail = {k: cleaned.pop(k) for k in ("repairs", "entities") if k in cleaned}
            cleaned["actions"] = {name: _clean(info) for name, info in actions.items()}
            cleaned.update(tail)
        fiches[domain] = cleaned

    meta: dict[str, Any] = {
        "generated_at": dt_util.now().replace(microsecond=0).isoformat(),
        "generator": f"entity_brief {version}".strip(),
        "ha_version": HA_VERSION,
        "counts": {
            "integrations": len(fiches),
            "core": sum(1 for f in fiches.values() if f.get("source") == "core"),
            "custom": sum(1 for f in fiches.values() if f.get("source") == "custom"),
        },
    }
    if domains:
        meta["scope"] = wanted
    if excluded:
        meta["excluded"] = len(excluded)
    return {"meta": meta, "integrations": fiches}


class _Dumper(yaml.SafeDumper):
    def ignore_aliases(self, data: Any) -> bool:
        return True


def _represent_list(dumper: yaml.SafeDumper, data: list[Any]) -> yaml.Node:
    flow = all(not isinstance(i, (dict, list)) for i in data)
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=flow)


_Dumper.add_representer(list, _represent_list)


def _dump(data: Any) -> str:
    return yaml.dump(data, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=120)


def dump_integrations(data: dict[str, Any]) -> str:
    """YAML en deux passes : l'index en tête donne la ligne de début de chaque fiche."""
    fiches: dict[str, Any] = data["integrations"]
    meta_text = _dump({"meta": data["meta"]})
    bodies = {
        domain: "".join("  " + line + "\n" for line in _dump({domain: fiche}).splitlines())
        for domain, fiche in fiches.items()
    }
    header_lines = HEADER.count("\n")
    meta_lines = meta_text.count("\n")
    index_start = header_lines + meta_lines + 1  # ligne « index: »
    index_line = {domain: index_start + 1 + i for i, domain in enumerate(fiches)}
    line = index_start + len(fiches) + 1  # « integrations: »
    starts: dict[str, int] = {}
    parts: list[str] = []
    for domain, body in bodies.items():
        starts[domain] = line + 1
        footer = f"  # fin de {domain} · retour à l'index : ligne {index_line[domain]}\n"
        parts.append(body + footer)
        line += body.count("\n") + 1
    index = (
        "index:"
        + (" {}\n" if not fiches else "\n")
        + "".join(f"  {domain}: {starts[domain]}\n" for domain in fiches)
    )
    return (
        HEADER
        + meta_text
        + index
        + "integrations:"
        + (" {}\n" if not fiches else "\n")
        + "".join(parts)
    )
