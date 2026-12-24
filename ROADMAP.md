# Feuille de route

Historique des versions : [CHANGELOG.md](CHANGELOG.md).

## Prévu

- Suivre les évolutions du module `admin_phone` : Entity Brief est l'intégration désignée pour publier ses nouvelles versions dans `ha-sdr`, puis les recopier.
- Recopier chaque nouvelle version du socle `hub_sdr` et des modèles SDR à la version suivante.

## Idées

- Un serveur MCP dédié et très restreint, qui ne donnerait à l'IA accès qu'à Entity Brief et à Package Keeper (lire l'inventaire, proposer un package, lancer les contrôles), sans aucun autre accès à l'instance.
- Hors-série Substack « Local first ne veut pas dire confidentiel ».

## Écarté

- Un bandeau d'Entity Brief dans l'éditeur d'automatisation (idée du 2026-12-24) : c'est le frontend de Home Assistant, impossible sans bricoler sa page.
- Surveiller les automatisations en erreur et les signaler dans Réparations : doublon avec Home Assistant, Spook, Sentinel et Sentinel Report. Sentinel Report signale, Entity Brief exporte (décision du référent du 2026-12-24).
- Écrire dans la configuration de Watchman pour y ajouter le fichier d'inventaire, même avec l'accord de l'occupant : retiré en 0.11.1, à la demande de la revue du catalogue (2026-11-29). Entity Brief donne seulement le motif à ajouter soi-même.
- Installer ou réclamer Package Keeper depuis Entity Brief : Package Keeper est seulement signalé, comme dépôt personnalisé hors catalogue (décision du 2026-12-09).

## Jalons

- 2026-11-28 : Entity Inventory devient Entity Brief (domaine `entity_brief`), le domaine `entity_inventory` étant déjà pris au catalogue.
- 2026-11-29 : entrée au catalogue du Marketplace.
- 2027-04 : plancher de Home Assistant porté à 2026.11 à la sortie de HA 2027.4 (règle commune SDR).

## Intégrations liées

- **Package Keeper** (`ha-package-keeper`, domaine `package_keeper`) : intégration séparée qui écrit les packages proposés par une IA, avec un panneau réservé aux administrateurs. Entity Brief reste en lecture seule.
- **Les autres intégrations SDR** reprennent `admin_phone.py` et `hub_sdr` depuis `ha-sdr`.
