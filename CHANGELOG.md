# Changelog : Entity Brief (anciennement Entity Inventory)

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions selon [SemVer](https://semver.org/lang/fr/). Les versions antérieures à la 0.9.0 sont résumées d'après l'historique git.

## [0.13.0] - 2026-12-24

### Ajouté
- **Étape suivante après un export par pièce** dans le panneau : les automatisations de la pièce, les indisponibles en tête.
  - **Télécharger le YAML** d'une automatisation : sa configuration est lue par l'API de l'éditeur de Home Assistant, et le fichier commence par des consignes pour l'IA en commentaires (noms de l'inventaire seulement, syntaxe actuelle, ni `!secret` ni IP en dur). Le navigateur télécharge le fichier : rien n'est écrit sur le serveur. Nouvelle commande WebSocket `entity_brief/automation_yaml` (administrateurs), qui ne lit ni n'écrit aucun fichier.
  - **Ouvrir dans Package Keeper**, seulement s'il est installé, pour reprendre l'automatisation dans un package. Sinon, ni lien ni mention : les consignes demandent alors une automatisation corrigée à coller dans l'éditeur.
  - **Automatisations sans pièce**, listées à part avec un lien pour les ouvrir et leur donner une pièce soi-même. Entity Brief ne modifie ni les automatisations ni leurs entités.
- README, « Action publique pour les autres intégrations » : `entity_brief.export` et ses champs deviennent un contrat public entre intégrations SDR (décision du référent du 2026-12-24). Tout changement incompatible sera annoncé ici, avec numéro de version selon SemVer.

### Modifié
- Exemple de demande à l'IA dans les README : plus d'alarme (règle commune SDR « Home Assistant n'est pas une alarme »), remplacée par « quand plus personne n'est à la maison ».
- CHANGELOG et ROADMAP : plus de numéro de demande d'un autre dépôt (règle commune SDR du 2026-12-24).

## [0.12.6] - 2026-12-22

### Ajouté
- **CONTRIBUTING.md** commun aux dépôts SDR (ha-sdr templates 1.1.0) : les issues sont bienvenues, les pull requests seulement après l'accord du mainteneur dans une issue. Section « Contributing » / « Contribuer » dans les deux README.
- **Socle `hub_sdr` 0.3.3** (ha-sdr `c257830`, empreintes vérifiées par un test) : une invitation discrète à mettre une étoile sur GitHub, affichée aux administrateurs après 7 jours, qui disparaît pour de bon au premier clic. Jamais de réparation ni de notification.

### Modifié
- **README au plan commun SDR** (templates 1.0.0), mêmes titres dans le même ordre en anglais et en français : ligne « Statut » sous la présentation, description du dépôt traduite en tête du README français, plus de numéro de version dans les titres, sections « Téléphone admin » et « Hub SDR » avant la suppression, commandes de développement du modèle.
- **ROADMAP au modèle SDR** : plus de rubrique « Fait » (l'historique est ici), rubriques Prévu, Idées, Écarté et Jalons.
- **Workflows du modèle SDR** : la release vérifie désormais que le tag correspond à la version de `manifest.json` au lieu de la réécrire.

## [0.12.5] - 2026-12-19

### Corrigé
- **Plus aucun accès disque sur la boucle d'événements** (leçon de la revue du catalogue, 2026-12-18) : la vérification du chemin d'un fichier à valider (`validate` avec `path`) passe par l'exécuteur, la comparaison avec le dossier de configuration pour Watchman ne lit plus le disque, et la détection d'une intégration qui remplace une intégration native (fichier des intégrations) passe aussi par l'exécuteur. Une garde dans les tests fait désormais échouer tout appel de ce genre.
- **Socle `hub_sdr` 0.3.2** (ha-sdr `75eaf0b`, empreintes vérifiées par un test) : plus aucun rechargement automatique de la page quand une nouvelle version est installée ; le bandeau propose un bouton « Recharger la page » (revue du catalogue).

### Modifié
- Le panneau vide ses éléments avec `replaceChildren()` : plus aucun `innerHTML`. Un test interdit `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `location.reload` et `sessionStorage` dans le panneau.

## [0.12.4] - 2026-12-17

### Corrigé
- **Syntaxe ancienne signalée seulement là où elle a un sens.** L'avis de `validate` prenait le `platform:` de n'importe quelle plateforme (capteur `derivative`, `template`, `rest`…) pour un ancien déclencheur, et un `service:` placé dans des données pour une ancienne action. Sur un jeu réel de 41 packages, des packages sans aucune syntaxe ancienne étaient marqués « à moderniser » par la vérification nocturne de Package Keeper. Désormais : `service:` seulement dans une étape d'action (y compris les actions des entités template, `turn_on`, `turn_off`…), `platform:` seulement dans un déclencheur, et `trigger:` / `condition:` / `action:` en liste seulement dans une automatisation ou une entité template à déclencheurs. Mêmes règles que le bouton « Moderniser » de Package Keeper 0.8.0 : un package signalé est un package que ce bouton sait réécrire.

## [0.12.3] - 2026-12-17

### Modifié
- **Lien « Fiche de l'intégration »** du Hub SDR : il ouvre la page d'Entity Brief sur le site SDR (https://www.systemedomotiqueresilient.fr/integrations/entity-brief/) au lieu de l'accueil du Substack (décision de Mathieu du 2026-12-14). Le même lien figure en tête des deux README.
- **Socle `hub_sdr` 0.3.1** (ha-sdr `637b56c`, empreintes vérifiées par un test) : lien vers le site SDR dans les pages « À propos ».
- **Workflow de validation** : zip de l'intégration construit à chaque push sur main (artefact du run, même contenu que le zip des releases) ; contrôle de la description et des topics du dépôt GitHub (règle SDR du 2026-12-14).

## [0.12.2] - 2026-12-09

### Modifié
- **Package Keeper présenté franchement** : il n'entrera pas au catalogue par défaut, qui refuse les intégrations écrivant du YAML de l'utilisateur. Sa fiche dans la page Compléments et la nouvelle section « Pour aller plus loin » du README disent qu'il s'agit d'un dépôt personnalisé, hors catalogue, qui écrit des fichiers YAML dans le dossier packages. Entity Brief se contente d'un lien que l'utilisateur choisit d'ouvrir : il n'installe rien, ne le réclame jamais et fonctionne entièrement sans lui.

## [0.12.1] - 2026-12-05

### Corrigé
- **Fichier des intégrations**, d'après un premier fichier réel (128 intégrations) :
  - une intégration chargée seulement comme plateforme YAML (`sensor: - platform: command_line`) était notée `setup: installed` ; elle est maintenant `yaml` ;
  - chaque réparation porte aussi sa clé `key` quand l'identifiant seul ne dit rien (ex. empreinte du Supervisor), et la gravité n'est plus écrite quand elle est absente.

## [0.12.0] - 2026-12-05

### Ajouté
- **Fichier des intégrations** `entity_brief_integrations.yaml` (décisions de Mathieu du 2026-11-25) : une fiche d'identité par intégration installée, pour que l'IA sache exactement laquelle est installée et lise son code à la bonne adresse.
  - Identité tirée du manifest uniquement (nom, version, native ou personnalisée, type, classe IoT, documentation, suivi des bugs, auteurs) ; adresse du code : dossier de `home-assistant/core` à la version installée de HA, ou dépôt GitHub déduit du manifest.
  - Mise en place (interface, YAML, installée sans configuration), entrées (titres masqués comme dans l'inventaire, état), actions et leurs champs (obligatoires à part), réparations ouvertes, nombre d'entités actives et liste complète des entités désactivées avec la raison.
  - Jamais les options ni les données des entrées de configuration, ni aucun état. Les intégrations écartées dans les options sont laissées de côté.
  - Index en tête (ligne de chaque fiche) et renvoi à l'index à la fin de chaque fiche, pour une lecture partielle.
  - Réécrit avec chaque inventaire complet. Export ciblé : champ `integrations` de l'action `entity_brief.export` (ne se combine pas avec une cible de pièces, étages, étiquettes ou domaines), et, dans le panneau, choix des intégrations et bouton *Générer le fichier des intégrations* (commande WebSocket `entity_brief/generate_integrations`, réservée aux administrateurs). Téléchargement et copie comme l'inventaire.
  - Consigne dans l'en-tête de l'inventaire : ne demander ce fichier que pour une question sur une intégration.

## [0.11.2] - 2026-11-29

### Modifié
- **Barème de qualité de Home Assistant** : auto-évaluation `quality_scale.yaml`, niveau argent visé et atteint. Chaque règle est marquée faite, non applicable (avec la raison) ou à faire. Vérificateur commun `tools/iqs_check.py` (ha-sdr quality_scale 1.0.0, copié tel quel, empreinte vérifiée) en test et en CI, plus des contrôles propres : sections du README citées, affirmations du manifest. Ajouts pour y arriver : `PARALLEL_UPDATES` sur les boutons et le capteur, section « Désinstallation » des README, couverture de tests ≥ 95 % exigée en CI pour le code propre à l'intégration (`.coveragerc`).
- **Socle `hub_sdr` 0.3.0** (ha-sdr `b55304c`, empreintes vérifiées par un test) : page **Compléments** dans le hub, et application Companion (QR code, liens des stores) dans les Réglages du hub. Entity Brief y propose **Package Keeper** (bouton « Installer » s'il est absent, « Ouvrir » s'il est installé). Non requis. L'application Companion sera proposée par le hub lui-même.

### Modifié (alignement sur les règles du Marketplace)
- Plus de `strings.json` : traductions complètes dans `translations/en.json` et `fr.json`.
- Version minimale de Home Assistant **2026.3.0** (`hacs.json`).
- README : section Installation et badges masqués dans le Marketplace (marqueurs `ha-marketplace:exclude`) ; la migration depuis Entity Inventory devient une section à part, toujours visible.
- Catégories du Marketplace : `ai_voice` (principale), puis `computers_network.cloud_developer_tools`.
- Vérificateur commun `iqs_check` 1.1.0 (ha-sdr `4facc19`).

## [0.11.1] - 2026-11-29

### Modifié (revue du catalogue)
- **Watchman : plus aucune écriture dans sa configuration.** Entity Brief ne modifie plus l'entrée de Watchman (`ignored_files`), même après confirmation. La réparation devient une **information** (sans bouton de correction) qui donne le motif à ajouter soi-même dans les options de Watchman (`<dossier>/entity_brief*.yaml`), ou propose d'exporter dans `/share` (chemin par défaut sur HAOS). Entity Brief lit toujours la configuration de Watchman, seulement pour retirer la réparation dès que l'export est couvert. Notification persistante et message au téléphone admin reformulés en conséquence.
- **Actions réservées aux administrateurs** : `entity_brief.export` et `entity_brief.validate` sont enregistrées avec `async_register_admin_service`. Un utilisateur non administrateur reçoit un refus (`Unauthorized`). Les appels sans utilisateur (automatisations, scripts, Package Keeper) restent autorisés.

### Retiré
- Le flow de correction Watchman (`WatchmanExceptionFlow`) et la mémoire du motif ajouté (`watchman_pattern`).

## [0.11.0] - 2026-11-28

### Changé : Entity Inventory devient Entity Brief
- **Nouveau nom et nouveau domaine** : `entity_inventory` → `entity_brief`, dépôt `ha-entity-brief`. Raison : une autre intégration, sans rapport (un inventaire visuel des entités), publiée au Marketplace après Entity Inventory, utilise le même domaine `entity_inventory`. Home Assistant ne peut pas installer deux intégrations de même domaine, et l'une écraserait l'autre dans `custom_components/`.
- **Ce qui change pour l'utilisateur** :
  - actions `entity_brief.export` et `entity_brief.validate` ;
  - fichier exporté `entity_brief.yaml` (et `entity_brief_<cible>.yaml`), motif `entity_brief*.yaml` pour Watchman ;
  - panneau à l'adresse `/entity-brief`, commandes WebSocket `entity_brief/…` ;
  - entity_id des boutons et du capteur (`button.entity_brief_…`).
- **Reprise des réglages** : si l'ancienne Entity Inventory SDR est encore installée, l'ajout d'Entity Brief propose ses réglages déjà remplis (dossier, filtres, téléphone admin) ; le nom du fichier passe d'`entity_inventory*.yaml` à `entity_brief*.yaml` dans le même dossier, pour que les deux n'écrivent pas le même fichier. L'autre intégration de domaine `entity_inventory` n'est jamais reprise (vérification du codeowner SDR, ou à défaut des clés d'options).
- **Téléphone admin** : Entity Brief n'est pas dans `SIBLING_PLATFORMS` d'admin_phone 1.3.0 ; les autres intégrations SDR la reconnaissent par la reconnaissance ouverte (codeowner SDR, marqueur, cible existante). Module inchangé.
- Le reste est identique à Entity Inventory 0.10.1 (Hub SDR, panneau, export, validation).

## [0.10.1] - 2026-11-28

### Ajouté
- **Brique du Hub SDR.** Socle `hub_sdr` **0.1.4** copié tel quel depuis `ha-sdr` (commit `934839f`), empreintes SHA-256 vérifiées par un test.
  - Seule intégration SDR installée : l'entrée de menu reste « Entity Inventory », à la même adresse `/entity-inventory`.
  - Avec d'autres intégrations SDR : une réparation propose de les regrouper sous une seule entrée « Hub SDR ». Rien ne change tant qu'elle n'est pas validée. L'adresse `/entity-inventory` reste valable.
  - Carte d'Entity Inventory dans la vue d'ensemble du hub : taille du dernier inventaire et packages cassés (commande WebSocket `entity_inventory/hub_status`, réservée aux administrateurs). Le dernier export compte, qu'il vienne du panneau, d'un bouton ou de l'action.
  - Page « À propos » fournie par le hub. La roue dentée de l'intégration ouvre toujours ses options.

### Modifié
- **Textes du panneau** (remarque de Mathieu) : l'introduction et l'étape 3 de « Comment s'en servir » ne parlent plus seulement d'automatisations, mais aussi de scripts, scènes, blueprints et packages.
- **Page en mode intégré** : dans le hub, pas de barre de titre propre ; la version reste affichée. Le rechargement après une mise à jour est géré par le hub (mécanisme propre retiré).
- Manifest : `repairs` remplace `panel_custom` dans `after_dependencies`. La réparation de regroupement du hub passe avant celle de Watchman dans `repairs.py`.

## [0.10.0] - 2026-11-27

### Ajouté
- **Panneau latéral « Entity Inventory »**, réservé aux administrateurs, pour s'en servir sans Samba :
  - **Générer** l'inventaire complet, ou ciblé par étage, pièce, étiquette ou domaine, choisis dans des listes. Le fichier est écrit au même endroit que par le bouton et l'action `entity_inventory.export`.
  - **Télécharger** depuis le navigateur ou l'application Companion, par une adresse signée valable 5 minutes et liée à la session de l'administrateur.
  - **Copier** dans le presse-papiers, avec un avertissement au-delà de 150 Ko (certaines IA refusent un collage aussi long : joindre le fichier est alors préférable). Repli automatique quand le presse-papiers moderne n'est pas disponible (accès en http local).
  - **Packages cassés** signalés en tête du résultat, avec un lien vers Package Keeper s'il est installé.
  - Liste des fichiers d'inventaire déjà présents, avec Télécharger et Copier.
  - Rechargement automatique du panneau après une mise à jour, comme Package Keeper.
- Réponse de l'action `export` : nouvelle clé `broken_packages` (nom du package → entités citées qui n'existent plus).

### Sécurité
- Commandes WebSocket `entity_inventory/overview` et `entity_inventory/generate` réservées aux administrateurs.
- La vue de téléchargement ne sert que les fichiers d'inventaire (`<nom de l'export>[_cible].yaml`, dans le dossier de l'export, sans lien symbolique) et vérifie que l'utilisateur est administrateur.
- Dépendances ajoutées au manifest : `http`, `websocket_api` (déjà chargées par Home Assistant) ; après : `frontend`, `panel_custom`.

## [0.9.2] - 2026-11-24

### Modifié
- **Module commun `admin_phone.py` 1.3.0** (dépôt `ha-sdr`, commit `bdbe0ec`, SHA-256 `38f74609…8ddf8`), copié tel quel.
  - Le capteur « Téléphone admin » porte le marqueur `admin_phone_convention: 1` (via `admin_sensor_attributes`). Une future intégration SDR sera reconnue sans republier le module.
  - Les intégrations SDR absentes de la liste fermée mais qui suivent la convention (manifest signé `@systemedomotiqueresilient`, marqueur, cible existante) sont proposées à l'installation.
  - Si le téléphone admin est une entité notify de l'application mobile, une notification avec image, tag ou lien passe par le service `notify.mobile_app_*` du même appareil. Entity Inventory n'en envoie pas encore : rien ne change à l'écran.

## [0.9.1] - 2026-11-21

### Modifié
- **Module commun `admin_phone.py` 1.2.0** (dépôt `ha-sdr`, commit `77a8992`, SHA-256 `1d720150…545b`), copié tel quel : le téléphone admin choisi dans **Outdoor Brief** est désormais proposé à l'installation, comme celui des autres intégrations SDR.

## [0.9.0] - 2026-11-20

### Ajouté
- **Téléphone admin**, la convention commune aux intégrations SDR. Le module `admin_phone.py` **1.1.0** est copié tel quel depuis le dépôt de référence `ha-sdr`. Son SHA-256 est `32b3619e975eaeb0606252b4cdca9f3d2402854193f88619cd4bde383b30e1f9`.
  - **Nouveau capteur « Téléphone admin »** : catégorie diagnostic, unique_id `<entry_id>_admin_notify_target`. Son état et son attribut `notify_service` valent la cible, ou `unknown` (None) si elle n'est pas définie.
  - **À l'installation**, la cible est préremplie avec la valeur publiée par une intégration sœur (Sentinel Report, Deferred Restart, Partition Map, Package Keeper). Plusieurs valeurs différentes donnent une liste de choix. Sans aucune valeur, ce sont les services `notify.mobile_app_*` puis les entités notify de l'app mobile qui sont proposés.
  - **La valeur est copiée dans `entry.data`**. Elle survit à la suppression d'une sœur, et l'options flow la modifie. Entity Inventory n'écrit jamais dans une autre intégration.
  - **Deux formes de cible sont acceptées**, un service `notify.mobile_app_*` ou une entité notify. L'envoi passe par `async_notify_admin`, qui ne bloque jamais une alerte en cas d'échec.
- **`ruff.toml`**, avec les mêmes règles que `ha-sdr`.
- **`VERSION`**, `CHANGELOG.md`, `ROADMAP.md` et `CLAUDE.md`.

### Modifié
- **L'option « Téléphone à prévenir » (`notify_entity`) devient « Téléphone admin » (`admin_notify_target`).** Elle est rangée dans `entry.data` au lieu des options.
- **Consigne d'initiative de l'en-tête.** La réponse de l'IA **commence** par signaler les packages cassés, les nomme **tous** (en commençant par le chauffage et la sécurité), puis **se termine** en proposant de les corriger. Un test réel avec Copilot avait montré une alerte placée en fin de réponse, incomplète et sans proposition de correction.
- **Le scanner de packages ignore les clés `example`**, c'est-à-dire les valeurs d'exemple des champs de script. On évite ainsi un faux « missing », comme `sensor.entite_manquante` dans `watchman_scripts`. Les clés `default` restent analysées, parce qu'une valeur par défaut peut servir à l'exécution.

### Migration
- **Entrée de config 1.1 → 1.2.** `options["notify_entity"]` est déplacé vers `data["admin_notify_target"]` avec la même valeur, et l'ancienne clé est retirée des options. Sans téléphone réglé, la cible vaut None. Rien n'est à ressaisir.

## [0.8.1] - 2026-11-18
- Export ciblé : les packages cassés sont toujours listés, et les compteurs de pièces et d'étages sont corrects.

## [0.8.0] - 2026-11-18
- Un bouton d'export par pièce, rangé dans la pièce, qui suit les créations, renommages et suppressions.

## [0.7.1] - 2026-11-17
- L'IA signale d'elle-même les packages cassés (consigne d'initiative).

## [0.7.0] - 2026-11-15
- Export ciblé par pièces, étages, étiquettes et domaines (action `export`, `write: false`).
- README en anglais et en français.

## [0.6.0] - 2026-11-15
- Section `packages` (defines / missing / disabled), `meta.ha_state` (démarrage), passerelles sans entrée.

## [0.5.4] - 2026-11-14
- Consigne sur les mises à jour durcie après un test réel.

## [0.5.3] - 2026-11-14
- Dissuader l'automatisation des mises à jour (consigne et avertissement de `validate`).

## [0.5.2] - 2026-11-14
- Passerelle des appareils (`via`), vérification du dossier de destination, alerte en cas d'export raté.

## [0.5.1] - 2026-11-14
- Notifications pour les actions requises, version de l'intégration dans `meta`.

## [0.5.0] - 2026-11-14
- Cohabitation avec Watchman (réparation en un clic), export dans `/share` par défaut.

## [0.4.0] - [0.4.3] - 2026-11-11 / 2026-11-12
- Action `entity_inventory.validate` et consignes pour l'IA. Elle accepte un fichier (`path`), détecte une entité notify appelée comme une action, et ne renvoie plus « valid: true » quand rien n'a été vérifié.

## [0.3.0] - 2026-11-11
- Adresses e-mail masquées, sortie allégée.

## [0.2.0] - 2026-11-11
- Filtres configurables, noms courts, correction des alias.

## [0.1.0] - 2026-11-11
- Première version : export YAML de la structure de Home Assistant pour une IA.
