# Entity Brief : consignes pour les agents

Intégration Home Assistant (domaine `entity_brief`). Elle exporte la structure de l'instance en YAML pour une IA, **sans aucun état**, et valide le YAML écrit par l'IA (action `validate`).

## Règles
- **Lecture seule** : on n'écrit jamais dans la configuration de l'occupant, dans une autre intégration ni dans l'entité d'une autre intégration. L'écriture de packages relève de Package Keeper, une intégration séparée.
- **Panneau (0.10.0)** : réservé aux administrateurs (`require_admin` pour le panneau et chaque commande WebSocket). Le téléchargement passe par une adresse signée et ne sert QUE les fichiers d'inventaire du dossier de l'export ; tout texte venant du serveur est inséré avec `textContent`. La version doit aussi être identique dans `PANEL_VERSION` (`frontend/entity-brief-panel.js`).
- **Jamais de contenu de package ni de valeur `!secret` dans l'export.** Les adresses e-mail sont masquées par défaut.
- **Aucune donnée personnelle dans le dépôt public**, ni dans les README, les tests ou les messages de commit : pas d'e-mail, de nom d'appareil réel, d'IP ni de coordonnées. Les commits utilisent l'adresse GitHub noreply.
- **Ne jamais modifier le code de Sentinel ni de Spook.**
- **Mathieu pousse lui-même les commits de ce dépôt**, à partir des patches qu'on lui fournit (`git am`).

## Module commun `admin_phone.py`
- **Référence** : dépôt GitHub privé `systemedomotiqueresilient/ha-sdr`, fichier `admin_phone/admin_phone.py`.
- **Il est copié TEL QUEL ici.** Ne jamais le modifier dans ce dépôt : toute évolution se fait dans `ha-sdr`, avec une nouvelle `MODULE_VERSION`, une entrée au CHANGELOG et des tests, puis le fichier est recopié.
- **Vérifier la copie** : son SHA-256 doit être identique à celui de `ha-sdr`. Le test `test_module_copy_and_versions` le contrôle.
- **Entity Brief est l'intégration désignée pour publier les évolutions du module.**
- **Synchronisation entre agents** : carnet Evernote dédié. Note 00 : le protocole. Note 01 : la spécification. Note 02 : le journal, où l'on ajoute ses entrées à la fin.
- **Convention** :
  - capteur de catégorie diagnostic, unique_id `<entry_id>_admin_notify_target` ;
  - état et attribut `notify_service` = la cible, ou None ;
  - valeur rangée dans `entry.data["admin_notify_target"]` ;
  - envoi par `async_notify_admin`.

## Socle `hub_sdr` (Hub SDR, 0.3.0 depuis Entity Brief 0.11.2)
- **Référence** : `ha-sdr/hub_sdr/` (spec : note 03 du carnet Evernote). Copié **tel quel** dans `custom_components/entity_brief/hub_sdr/`, jamais modifié ici ; le test `test_hub_copy_identical` vérifie les SHA-256 du `CHANGELOG_hub_sdr.md`.
- La page est posée par le hub à `/entity-brief` (`async_join_hub` dans `panel.py`). En mode intégré (`hub.embedded`), pas de barre de titre ; le rechargement après mise à jour est géré par le hub. `config_panel` reste False (options flow).

## Barème de qualité (`quality_scale.yaml`)
- Auto-évaluation selon le barème de qualité de Home Assistant, **niveau argent** visé. Chaque règle : `done`, `exempt` avec une raison vérifiable, ou `todo`. Aucune règle bronze ou argent ne doit rester `todo` (test `tests/test_quality_scale.py`).
- Toute évolution qui touche une règle met le fichier à jour dans le même commit. Une affirmation qu'on peut contester doit pouvoir être prouvée par le code ou un test.
- Vérificateur commun `tools/iqs_check.py`, copié **tel quel** depuis ha-sdr (`quality_scale/`, empreinte contrôlée par `tests/test_quality_scale.py`) ; avant une publication : `python3 tools/iqs_check.py custom_components/<domaine> --core <copie de home-assistant/core>`.
- Couverture ≥ 95 % du code propre (`.coveragerc`, hors modules copiés de ha-sdr), exigée en CI.

## Versions
La version doit être identique dans `manifest.json`, `const.py` (`VERSION`), le fichier `VERSION` et `PANEL_VERSION` du panneau. Un test le vérifie. Il faut aussi tenir à jour `CHANGELOG.md` et `ROADMAP.md`.

## Vérifications avant de livrer
```bash
python3 -m pytest -q --cov=custom_components/entity_brief   # couverture ≥ 50 %
ruff check custom_components/
cd ../ha-core && python3 -m script.hassfest --action validate --integration-path ../ha-entity-brief/custom_components/entity_brief
```

## Package Keeper (hors catalogue)
- Package Keeper a été refusé au catalogue par défaut (2026-12-08) : il écrit du YAML de l'utilisateur. Entity Brief peut le **signaler** (page Compléments, README), toujours présenté comme « dépôt personnalisé, hors catalogue, qui écrit des fichiers YAML dans le dossier packages ».
- Interdit : l'installer ou ajouter son dépôt par programme, le réclamer par une réparation ou une notification, en faire dépendre une fonction, le citer dans les réponses de `validate`, embarquer son code.
