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

## Socle `hub_sdr` (Hub SDR, 0.3.3 depuis Entity Brief 0.12.6)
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

## Automatisations de l'éditeur (0.13.0)
- Après un export par pièce, le panneau liste les automatisations de la pièce (registre des entités et état public) ; leur configuration est lue par le panneau avec l'API de l'éditeur de HA (`GET config/automation/config/<id>`), jamais en lisant `automations.yaml`. `automation_yaml` ne fait que la mettre en YAML avec les consignes ; le fichier se télécharge dans le navigateur (Blob), rien n'est écrit sur le serveur.
- Pas de surveillance des automatisations ni de réparation à leur sujet : c'est le rôle de HA, Spook, Sentinel et Sentinel Report (décision du 2026-12-24, « Sentinel Report signale, Entity Brief exporte »). On ne touche ni à l'automatisation ni à son entité (pièce comprise) : liens seulement.
- **Contrat public** : `entity_brief.export` et ses champs (`areas`, `floors`, `labels`, `domains`, `integrations`, `write`). Un changement incompatible s'annonce dans la note 02 et le CHANGELOG, avec numéro selon SemVer.

## Package Keeper (hors catalogue)
- Package Keeper a été refusé au catalogue par défaut (2026-12-08) : il écrit du YAML de l'utilisateur. Entity Brief peut le **signaler** (page Compléments, README), toujours présenté comme « dépôt personnalisé, hors catalogue, qui écrit des fichiers YAML dans le dossier packages ».
- Lien « Ouvrir dans Package Keeper » (0.13.0) : affiché seulement si `package_keeper` est chargé, simple navigation vers `/package-keeper?automation=<id>` ; sans lui, aucune mention, et le téléchargement reste disponible.
- Interdit : l'installer ou ajouter son dépôt par programme, le réclamer par une réparation ou une notification, en faire dépendre une fonction, le citer dans les réponses de `validate`, embarquer son code.

## Lien « Fiche de l'intégration » (2026-12-14)
- La clé `substack_url` du descripteur du hub pointe vers la page du site SDR : https://www.systemedomotiqueresilient.fr/integrations/entity-brief/ (renommage de la clé prévu dans hub_sdr 0.4.0). Le même lien figure en tête des deux README.

## Liste de fin de version obligatoire (note 00, mise à jour du 2026-12-19)
Une version n'est terminée que si tout est fait dans le même tour de travail que le code :
1. CHANGELOG et versions cohérents partout (manifest, const, VERSION, panneau).
2. **Fiche du site** : `src/content/integrations/entity-brief.md` dans le dépôt `systemedomotiqueresilient/sdr-site` (accès en écriture par add_repo push, seulement cette fiche) : version, miseAJour, texte, ligne du journal des versions. Pas de tableau. Les fiches Notion n'existent plus.
3. **Suivi** : ligne « Entity Brief » de `SUIVI.md` dans `systemedomotiqueresilient/sdr-suivi-integrations` ; `git pull --rebase` avant ; commit « Entity Brief : <changement> », une intégration par commit.
4. Entrée dans la note 02 : version, commit, points 2 et 3 faits ou impossibles.
5. Bundle avec HEAD (`git bundle list-heads` doit montrer HEAD et main), identité Git conforme.
Un changement de statut sans version (PR, refus, nouvelle exigence de HA) déclenche les points 2 à 4.

## Leçons de la revue du catalogue (note 00, 2026-12-18)
- Pas d'`allowlist_external_dirs`.
- Aucune donnée interne d'une autre intégration (`hass.data` d'une autre intégration, signaux privés).
- Aucun rechargement de page sans geste de l'utilisateur ; aucun `innerHTML` (construction par `createElement` / `textContent` ; `replaceChildren()` pour vider). Un test l'interdit dans le panneau.
- Imports de `homeassistant.components.<x>` limités aux noms de son `__all__` dans la version courante de HA.
- **Aucun accès disque sur la boucle d'événements** (stat, realpath, resolve, exists, is_file, open…) : tout passe par `hass.async_add_executor_job`. La garde `no_disk_access_in_event_loop` de `tests/conftest.py` fait échouer tout test qui en fait.

## Règles communes à retenir (note 00)
- **Jamais de numéro de PR ou d'issue d'un autre dépôt** (owner/dépôt#n, adresse, ni même « #n ») dans un message de commit ou le CHANGELOG (2026-12-24).
- **« Home Assistant n'est pas une alarme »** : jamais présenter HA ni Entity Brief comme un dispositif d'alarme ou de sécurité ; écrire « alerte », « notification » ou « avertissement ».
- **Identité Git** : auteur et committer `systemedomotiqueresilient <317274367+systemedomotiqueresilient@users.noreply.github.com>` ; Claude comme co-auteur accepté ; jamais l'ancienne adresse noreply sans l'id, ni une adresse personnelle. Contrôle : `git log --all --format='%an <%ae> | %cn <%ce>' | sort -u`.
- **CHANGELOG** : phrase d'en-tête Keep a Changelog 1.1.0 (fr) et SemVer ; rubriques Ajouté, Modifié, Obsolète, Supprimé, Corrigé, Sécurité.
- **Dépôt GitHub** : description en anglais ; zip construit à chaque push sur main (job `build-zip` de `validate.yml`) ; topics fixés par Mathieu avec `gh repo edit`, contrôlés par le job `repository`.
- **Ressources proposées, jamais copiées** : blueprints, modèles et entrées sont proposés par un bouton natif de HA ou un texte à copier, jamais écrits par l'intégration.
- **README, ROADMAP, CONTRIBUTING, workflows** : modèles SDR de `ha-sdr/templates` (1.1.0) appliqués en 0.12.6. README.md et README.fr.md ont les mêmes titres dans le même ordre ; ROADMAP sans rubrique « Fait » ; CONTRIBUTING.md copié tel quel. La clé `documentation` du manifest pointe vers le dépôt GitHub (invitation à l'étoile du hub 0.3.3).
