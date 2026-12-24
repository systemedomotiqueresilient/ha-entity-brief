# Entity Brief

🇬🇧 **English** · 🇫🇷 [Français](README.fr.md)

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-entity-brief/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-entity-brief/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/systemedomotiqueresilient/ha-entity-brief)](https://github.com/systemedomotiqueresilient/ha-entity-brief/releases)
<!-- ha-marketplace:exclude-end -->

> **Formerly Entity Inventory.** The integration changed its name and domain in 0.11.0 (`entity_inventory` → `entity_brief`): another, unrelated integration also uses the `entity_inventory` domain, and Home Assistant cannot install two integrations with the same domain. If you had Entity Inventory: install Entity Brief, its settings are taken over during setup, then remove Entity Inventory. The buttons' entity_ids and the exported file name change (`entity_brief.yaml`).

**Give an AI the floor plan of your home, not the keys.**

Entity Brief exports the *structure* of your Home Assistant — floors, areas, devices, entities and the values they accept — to a compact YAML file. You attach it to a conversation with the AI of your choice so it can write automations, scripts or packages with the **right `entity_id`s** and the **right modes**, without any access to your instance.

- 🔒 **No remote access**: no MCP, no token, no open API. The AI only sees a file you can read first.
- 🧹 **No private-life data**: no states, no history, no GPS coordinates, no IP addresses. Attributes go through an allow-list.
- 🧠 **Built for LLMs**: area → device → entity hierarchy, compact lists, and a header that tells the AI how to read the file.

**Status:** In the Home Assistant Marketplace catalog.

📖 **Integration page** (in French): [https://www.systemedomotiqueresilient.fr/integrations/entity-brief/](https://www.systemedomotiqueresilient.fr/integrations/entity-brief/)

<!-- ha-marketplace:exclude-start -->
## Installation

### Marketplace (Home Assistant 2026.11+)

*Settings → Marketplace* → search for **Entity Brief** → Install.

Until the integration is in the catalog: *Settings → Marketplace* → **Add from link** (top right) → `https://github.com/systemedomotiqueresilient/ha-entity-brief` → Add. The Marketplace asks you to connect a GitHub account to add a custom repository (no access to your private repositories, no write access). The “Open in HACS” button below also leads to the right Marketplace page.

### HACS (before 2026.11)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-entity-brief&category=integration)

Or *HACS → ⋮ → Custom repositories* → the repository URL, type **Integration**.

### Manual

Copy `custom_components/entity_brief/` into `/config/custom_components/` and restart.
<!-- ha-marketplace:exclude-end -->

## Migrating from Entity Inventory

1. Install Entity Brief as described in *Installation*, then restart if the Marketplace asks for it.
2. *Settings → Devices & services → Add integration → Entity Brief*: the form takes over Entity Inventory's settings (folder, filters, admin phone). Only the file name changes: `entity_brief.yaml`.
3. Check, submit, then remove Entity Inventory (*Devices & services → Entity Inventory → ⋮ → Delete*, then uninstall it from the Marketplace).
4. Update what referred to the old name: automations calling `entity_inventory.export` (→ `entity_brief.export`), `button.entity_inventory_…` buttons on your dashboards, and the file path you give your AI.

## Configuration

*Settings → Devices & services → Add integration → Entity Brief*, then choose the output file:

- default: `/share/entity_brief.yaml` on HAOS / Supervised (reachable over Samba, out of Watchman's reach), `/config/entity_brief.yaml` otherwise;
- a relative path is relative to `/config`; absolute paths are accepted (e.g. `/share/entity_brief.yaml`);
- **`/config/www` is refused**: that folder is served without authentication under `/local/`;
- the folder is checked as soon as you enter it: outside `/config` it must already exist (on a Docker or Core install, `/share` does not exist and is never created). Under `/config`, a missing sub-folder is created on the first export.

| Option | Default | Effect |
|---|---|---|
| Include configuration entities | no | calibrations, LED mode, "check for update" buttons… |
| Include diagnostic entities | no | signal, LQI, voltage, last seen… — **batteries are always kept** |
| Integrations to exclude | none | e.g. `proxmoxve`, `sentinel`, `sentinel_report`: none of their entities are exported |
| Hide e-mail addresses | yes | any address found in a name becomes `[email]` |
| Analyse packages | yes | lists package files, what they create and what they cite that no longer exists |
| One export button per area | yes | a button placed in each area, shown by area dashboards |
| Admin phone | pre-filled if another SDR integration already has one | `notify.mobile_app_*` service or `notify.*` entity (Companion app) alerted when action is required |

The file states in `meta.filters` and `meta.counts.excluded` what was filtered out, so the AI knows a missing entity may still exist. Disabled entities are never listed (only counted).

Order of magnitude on a real 2,400-entity installation: **470 KB → 170 KB** (≈ 146k → 55k tokens) with the default filters, **≈ 135 KB** (≈ 42k tokens) when monitoring integrations are also excluded. A targeted export of one area fits in a few KB.

Everything can be changed later through *Configure*.

## Usage

### The “Entity Brief” panel (the simplest way)

In the sidebar, for administrators. If other SDR integrations are installed (Package Keeper, Partition Map…), Home Assistant offers, through a repair, to group them under a single **Hub SDR** entry; the `/entity-brief` address keeps working. No need for Samba:
1. **Generate**: the full inventory, or a targeted one by picking floors, areas, labels or domains.
2. **Download** the file, then attach it to your conversation with the AI. This also works from the Companion app.
3. Or **Copy** the inventory and paste it into the conversation. Above 150 KB the panel warns you: some AIs refuse such a long paste, attaching the file is then better.

**After an export by area** (0.13.0), the panel lists the automations of that area, unavailable ones first:
- **Download the YAML** of one of them, to attach with the area's inventory. Its configuration is read through Home Assistant's automation editor, and the file starts with instructions for the AI, as YAML comments: use only the names of the inventory, write current syntax, no `!secret` and no hard-coded IP address. Nothing is written on the server: the file is downloaded by the browser.
- If Package Keeper is installed, an **Open in Package Keeper** link also lets it take the automation over in a package.
- Automations **without an area** are listed in their own section, with a link to open them: give them an area yourself (⋮ menu → *Settings* → *Area*). Entity Brief never changes an automation nor its entity.

Broken packages (citing entities that no longer exist) are reported as soon as the inventory is generated. The file is written to the same place as with the buttons below.

### Buttons and action

- the **Export inventory** button (its state shows the date of the last export);
- an **Export inventory *Area*** button in each area, producing the targeted export of that area (`entity_brief_bathroom.yaml`). It is placed in its area: the automatic dashboards and the areas dashboard show it without any card to add. Buttons follow areas (creation, renaming, deletion); a button you move by hand is never moved back;
- or the `entity_brief.export` action, which returns the path and the counters.

The `entity_brief.export` and `entity_brief.validate` actions are reserved for administrators. Automations and scripts can still call them.

Automatic export every night:

```yaml
automation:
  - alias: Nightly inventory
    triggers:
      - trigger: time
        at: "03:00:00"
    actions:
      - action: entity_brief.export
```

If an export fails (folder gone, read-only disk…), a **persistent notification** says so and the admin phone is notified: otherwise a failed nightly export would go unnoticed and the AI would work on an outdated inventory. The folder is also checked at every startup. One alert per situation; it disappears with the next successful export.

### Targeted export

To give the AI only what it needs, the action accepts a target:

```yaml
action: entity_brief.export
data:
  areas: [bathroom]           # areas (area_id)
  floors: [upstairs]          # floors: all their areas
  labels: [heating]           # labels carried by the entity or its device
  domains: [climate]          # entity domains
```

- Within one criterion, any value matches (`areas: [toilet, hallway]` = either one); across criteria, all must match (`areas` + `domains` = the thermostats of those areas).
- The result goes to a **separate file** named after the target (`entity_brief_bathroom.yaml`): the full export is left untouched.
- The full header is kept, and `meta.scope` tells the AI the inventory is **partial**: it knows a missing entity may exist elsewhere, and that a whole category or a conflict check needs the full export.
- Packages that create or cite an entity of the target are listed, plus **every broken package** of the installation: a vanished sensor can no longer be tied to an area, and a broken package must not go unnoticed in an extract.
- An unknown area, floor or label is refused with the list of valid values, instead of producing an empty file.
- `write: false` writes nothing: the inventory is only returned in the action response, to copy from the developer tools.

Beginners give the full export; more advanced users choose what they share.

### Public action for other integrations

`entity_brief.export` is a **public contract** between SDR integrations: an integration that shows a problem tied to an area, a floor or a label may offer an *Export the inventory of {area}* button that calls it. Its fields are `areas`, `floors`, `labels`, `domains`, `integrations` and `write`. Any incompatible change to them is announced in the CHANGELOG and raises the version number according to SemVer. Other integrations detect Entity Brief only by the existence of this action, never through its internal data, and call it only on a click by an administrator.

Then, in the conversation with the AI: *"Here is my home inventory. Write a package that sets every radiator upstairs to eco when nobody is home."*

## Integrations file

Next to the inventory, Entity Brief writes **`entity_brief_integrations.yaml`**: one identity card per installed integration, so that an AI knows **exactly which integration** you have and where to read **its** code, instead of guessing from a web search that may confuse two integrations with similar names. It is also handy when you develop your own integrations (is this integration installed? configured? which actions does it offer?).

Each card contains, and nothing else:
- **identity, from the manifest only**: name, version, built-in (`core`) or custom, type, IoT class, documentation, issue tracker, code owners;
- **where its code is**: for a built-in integration, its folder in `home-assistant/core` at your Home Assistant version; for a custom one, the GitHub repository found in its manifest;
- **how it is set up**: through the UI (entries, with titles masked like in the inventory, and their state), in YAML, or installed but not configured;
- the **actions** it offers, with their fields (required ones listed apart);
- its open **repairs**;
- the **number of active entities** (they are already in the inventory) and the full list of **disabled entities** with the reason (`user`, `integration`…), so that the AI can suggest enabling one rather than a workaround.

**Never**: the options or data of config entries (tokens, passwords, addresses), nor any state. Integrations excluded in the options are left out too.

An **index** at the top gives the line where each card starts, and each card ends with the line of the index: an AI that reads files itself can jump straight to one card.

- **When**: rewritten with every **full** inventory (button, nightly export, action without a target). A targeted inventory does not touch it.
- **Targeted**: in the panel, pick one or more integrations then *Generate the integrations file*; or the action with `integrations: [zha]` (`entity_brief_integrations_zha.yaml`, nothing else is written). `integrations` cannot be combined with `areas`, `floors`, `labels` or `domains`.
- The inventory's header tells the AI to ask you for this file **only** when the question is about an integration.

## Living with Watchman

[Watchman](https://github.com/dummylabs/thewatchman) scans the `.yaml` files in `/config` and reports every cited entity that is missing, unavailable or unknown. An export stored in `/config` would add hundreds of false positives (buttons, scenes, text-to-speech… are normally `unknown`).

- On HAOS the export goes to `/share` by default: Watchman does not see it.
- If you choose a path inside `/config` and Watchman is installed, an **information repair** appears (*Settings → System → Repairs*). It gives the pattern to add yourself to the ignored files in Watchman's options: `entity_brief*.yaml` (in the export folder), which covers the full export and targeted exports. Alternatively, choose a path outside `/config`, such as `/share/entity_brief.yaml`.
- **Entity Brief never modifies Watchman's configuration**: it belongs to another integration, which owns its format. Entity Brief only reads it, to remove the repair as soon as the export is covered (at the next export or restart).
- So you don't miss it among other repairs, a **persistent notification** is created and, if you chose an **admin phone** in the options, it receives a notification. Only once per situation: no reminder at every export or restart.
- Drafts to validate can also go to `/share/ai/` (`path: /share/ai/draft.yaml`) for the same reason.

## Checking what the AI wrote

The `entity_brief.validate` action checks AI-written YAML against your real instance. Two ways to give it the YAML:

**1. As a file (recommended).** Save the AI's answer, for example to `/config/ai/draft.yaml` (file editor, Samba…), then in *Developer tools → Actions*:

```yaml
action: entity_brief.validate
data:
  path: ai/draft.yaml
```

The path is relative to `/config` (or absolute under `/share`). Only `.yaml`/`.yml` files are accepted, never `secrets.yaml`.

The file contains **only** the AI's YAML (`alias:`, `triggers:`, `actions:`…), not the `action: entity_brief.validate` call nor a `raw` block. The response reports `entities_checked` and `actions_checked`: YAML in which nothing could be checked is declared invalid rather than wrongly correct.

**2. By copy-paste.** The developer tools render `{{ … }}` templates *before* calling the action: YAML containing `{{ trigger.to_state.name }}` fails with `'trigger' is undefined`. Wrap it in a `raw` block:

```yaml
action: entity_brief.validate
data:
  yaml: |
    {% raw %}
    triggers:
      - trigger: numeric_state
        entity_id: sensor.living_room_battery
        below: 15
    actions:
      - action: notify.send_message
        target:
          entity_id: notify.my_phone
        data:
          message: "{{ trigger.to_state.name }}: {{ trigger.to_state.state }} %"
    {% endraw %}
```

Without changing anything, the response lists:

- **errors**: unknown entity or action, an entity called as an action (e.g. `action: notify.my_phone` instead of `notify.send_message`) (including inside `states('…')` templates), `preset_mode` / `option` / `hvac_mode` outside the allowed values (with the correct list), unquoted `off` read as a boolean, `numeric_state` on a non-numeric entity (`group.*`, `binary_sensor`…);
- **warnings**: disabled entity, action applied to an entity of another domain, legacy syntax (`platform:`, `service:`, `trigger:` instead of `triggers:`…), **automated updates** (`update.install`, `hassio.addon_update`, Zigbee2MQTT OTA), with a stronger warning for `update.install` on `all` or without a target, and without `backup: true`.

> **Updates: always a human decision.** Many tutorials suggest installing updates automatically at night. An update can break an integration, require a migration or a restart: it should be started by hand, when someone can react. The inventory header asks the AI not to provide any installation YAML in its first answer, to suggest an "update available" notification instead and to wait for explicit confirmation; validation flags it with a warning. Nothing is forbidden: the decision stays with the occupant.

What validation cannot see: an incomplete list ("all batteries" with some missing) or questionable logic. Read it anyway.

## Going further: applying the AI's proposals

Entity Brief is read-only and stays that way: it never writes your configuration. To save the packages proposed by the AI from a panel, with a configuration check and automatic rollback, there is a separate, optional integration: [Package Keeper](https://github.com/systemedomotiqueresilient/ha-package-keeper). It is a **custom repository, not in the default catalog**: it writes YAML files in your packages folder, which the catalog does not accept. You install it yourself, from a link, if you want it; Entity Brief works fully without it.

## File content

```yaml
meta:          # HA version, date, counters
floors:        # floor_id → name, level
labels:        # label_id → name
areas:         # area_id → devices → entities (+ entities without a device)
  living_room:
    name: Living room
    floor: ground_floor
    devices:
      - name: Living room radiator
        manufacturer: NodOn
        integration: zha
        via: Zigbee coordinator   # gateway: where the device is renamed or removed
        entities:
          - id: climate.living_room_radiator
            hvac_modes: [heat, 'off']
            preset_modes: [comfort, eco, away, none]
unassigned:    # devices / entities without an area
no_registry:   # YAML entities without unique_id
packages:      # package files: what they create, what they cite that is gone
  toilet_derivatives:
    file: packages/toilet_derivatives.yaml
    description: "Package: toilet derivatives"   # first comment line of the file
    defines: [sensor.toilet_temperature_rate]
    missing: [sensor.0x00124b002a50b200_temperature]   # → broken package
```

| Exported | Never exported |
|---|---|
| entity_id, name, area, floor, labels, aliases | current states, history |
| device: name, manufacturer, model, integration, gateway (`via`) | GPS coordinates, IP addresses, dynamic attributes |
| device_class, unit, state_class, category | internal device identifiers |
| `options`, `hvac_modes`, `preset_modes`, `event_types`, min/max… | |

The attribute allow-list lives in [`const.py`](custom_components/entity_brief/const.py).

> ⚠️ **Names** are exported as they are (areas, devices, calendars…). Some monitoring integrations name their sensors after the title of the accounts they watch: e-mail addresses are masked in names, but an `entity_id` may contain a "slugified" form of one (it must stay exact for the AI). Exclude those integrations if needed, and read the file before sharing it.

## Packages

An AI only fixes what it is shown. When a sensor is replaced, every package that cites it breaks silently, and nothing tells the AI those packages exist. The `packages` section points them out: for each file declared under `homeassistant: packages:` (any folder, `!include_dir_named`, `!include_dir_merge_named` or inline), it gives:

- `defines`: the entities the file creates (no need to recreate them elsewhere — the usual source of `_2` duplicates);
- `missing`: cited entities that **no longer exist**;
- `disabled`: cited entities that are disabled;
- `description`: the first comment line of the file.

**File contents are never exported**, only their names and `entity_id`s. Files are read-only, using Home Assistant's own loader; `!secret` values never leave. If `configuration.yaml` cannot be read, the section is omitted (`meta.packages_error`) without blocking the export.

### Suggested naming convention

Two habits make this section much more useful, to the AI and to you:

1. **A file name that says the area and the purpose**: `toilet_derivatives.yaml`, `home_average_temperature.yaml` rather than `deriv_wc.yaml` or `test2.yaml`.
2. **A first comment line** describing the package, copied as is:

```yaml
# Package: toilet — temperature and humidity derivatives (SNZB-02P sensor)
sensor:
  - platform: derivative
    ...
```

## Startup state

An export started while Home Assistant is still starting (for example by an automation triggered at startup) may be incomplete: YAML entities without `unique_id` not created yet, some values missing. It is marked `meta.ha_state: starting`, and the header asks the AI to point it out.

## Admin phone

Entity Brief shares a convention with the other SDR integrations (Sentinel Report, Deferred Restart, Partition Map…): each one creates its own **Admin phone** entity (a diagnostic sensor) showing where it sends its alerts.

- **At installation**, the field is pre-filled with the phone already chosen in another SDR integration. If several different ones exist, they are offered as a choice. If there are none, the Companion app phones are offered.
- **The value is copied into Entity Brief.** Removing the integration that suggested it does not lose it, and you can change it at any time through *Configure*.
- **Read-only**: Entity Brief reads the other integrations' entity but never writes to it.
- **Upgrading from 0.8.x**: the "phone to notify" you already set is carried over automatically, nothing to enter again.

## Hub SDR

When several SDR integrations are installed, Home Assistant offers, through a repair, to group their panels under a single **Hub SDR** sidebar entry. Entity Brief then has its own page there (the `/entity-brief` address keeps working), with a **Complements** page that suggests Package Keeper.

## Removal

1. *Settings → Devices & services → Entity Brief → ⋮ → Delete*. The buttons, the sensor and the panel disappear; the repairs and notifications of Entity Brief are removed.
2. Uninstall it from the Marketplace (or delete `custom_components/entity_brief`), then restart Home Assistant.
3. The export files (`entity_brief*.yaml`, in `/share` by default) are yours: delete them if you no longer need them. Entity Brief wrote nothing else.

## Development

```bash
pip install -r requirements_test.txt
pytest --cov
ruff check custom_components/ tests/
python tools/iqs_check.py custom_components/entity_brief
```

Releasing a version: set the version in `manifest.json`, `const.py`, `VERSION` and the panel, then create a GitHub release tagged `vX.Y.Z` with the same number. The `release.yml` workflow checks that the tag matches `manifest.json` and attaches `entity_brief.zip`.

## Contributing

Issues are welcome. Pull requests only after the maintainer's explicit approval in an issue: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
