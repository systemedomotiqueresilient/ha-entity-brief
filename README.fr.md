# Entity Brief

🇬🇧 [English](README.md) · 🇫🇷 **Français**

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-entity-brief/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-entity-brief/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/systemedomotiqueresilient/ha-entity-brief)](https://github.com/systemedomotiqueresilient/ha-entity-brief/releases)
<!-- ha-marketplace:exclude-end -->

*Exporte la structure de votre Home Assistant (étages, pièces, appareils, entités), sans aucun état, pour qu'une IA écrive des automatisations avec les vrais noms.*

> **Anciennement Entity Inventory.** L'intégration a changé de nom et de domaine en 0.11.0 (`entity_inventory` → `entity_brief`) : une autre intégration, sans rapport, utilise aussi le domaine `entity_inventory`, et Home Assistant ne peut pas installer deux intégrations de même domaine. Si vous aviez Entity Inventory : installez Entity Brief, ses réglages sont repris à l'installation, puis supprimez Entity Inventory. Les entity_id des boutons et le nom du fichier exporté changent (`entity_brief.yaml`).

**Donnez à une IA le plan de votre maison, pas les clés.**

Entity Brief exporte la *structure* de votre Home Assistant — étages, pièces, appareils, entités et les valeurs qu'elles acceptent — dans un fichier YAML compact. Vous le joignez à une conversation avec l'IA de votre choix pour qu'elle rédige automatisations, scripts ou packages avec les **bons `entity_id`** et les **bons modes**, sans qu'elle ait le moindre accès à votre instance.

- 🔒 **Aucun accès distant** : pas de MCP, pas de jeton, pas d'API ouverte. L'IA ne voit qu'un fichier que vous relisez.
- 🧹 **Aucune donnée de vie privée** : ni états, ni historique, ni coordonnées GPS, ni IP. Les attributs passent par une liste blanche.
- 🧠 **Pensé pour les LLM** : hiérarchie pièce → appareil → entité, listes compactes, en-tête qui explique à l'IA comment lire le fichier.

**Statut :** au catalogue du Marketplace de Home Assistant.

📖 **Fiche de l'intégration** : [https://www.systemedomotiqueresilient.fr/integrations/entity-brief/](https://www.systemedomotiqueresilient.fr/integrations/entity-brief/)

<!-- ha-marketplace:exclude-start -->
## Installation

### Marketplace (Home Assistant 2026.11+)

*Paramètres → Marketplace* → rechercher **Entity Brief** → Installer.

Tant que l'intégration n'est pas encore au catalogue : *Paramètres → Marketplace* → **Ajouter grâce à un lien** (en haut à droite) → `https://github.com/systemedomotiqueresilient/ha-entity-brief` → Ajouter. Le Marketplace demande de connecter un compte GitHub pour ajouter un dépôt personnalisé (sans accès à vos dépôts privés ni droit d'écriture). Le bouton « Ouvrir dans HACS » ci-dessous mène aussi à la bonne page du Marketplace.

### HACS (avant 2026.11)

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-entity-brief&category=integration)

Ou *HACS → ⋮ → Dépôts personnalisés* → l'URL du dépôt, type **Intégration**.

### Manuelle

Copier `custom_components/entity_brief/` dans `/config/custom_components/` et redémarrer.
<!-- ha-marketplace:exclude-end -->

## Migration depuis Entity Inventory

1. Installez Entity Brief comme indiqué dans *Installation*, puis redémarrez si le Marketplace le demande.
2. *Paramètres → Appareils et services → Ajouter une intégration → Entity Brief* : le formulaire reprend les réglages d'Entity Inventory (dossier, filtres, téléphone admin). Seul le nom du fichier change : `entity_brief.yaml`.
3. Vérifiez, validez, puis supprimez Entity Inventory (*Appareils et services → Entity Inventory → ⋮ → Supprimer*, puis la désinstaller depuis le Marketplace).
4. Mettez à jour ce qui citait l'ancien nom : automatisations qui appellent `entity_inventory.export` (→ `entity_brief.export`), boutons `button.entity_inventory_…` dans vos tableaux de bord, et chemin du fichier donné à votre IA.

## Configuration

*Paramètres → Appareils et services → Ajouter une intégration → Entity Brief*, puis choisir le fichier de sortie :

- défaut : `/share/entity_brief.yaml` sur HAOS / Supervised (accessible par Samba, hors de portée de Watchman), `/config/entity_brief.yaml` sinon ;
- chemin relatif = relatif à `/config`, chemin absolu accepté (ex. `/share/entity_brief.yaml`) ;
- **`/config/www` est refusé** : ce dossier est servi sans authentification sur `/local/`.
- le dossier est vérifié dès la saisie : hors de `/config`, il doit déjà exister (sur une installation Docker ou Core, `/share` n'existe pas et n'est jamais créé). Sous `/config`, un sous-dossier manquant est créé au premier export.

| Option | Défaut | Effet |
|---|---|---|
| Inclure les entités de configuration | non | calibrations, mode LED, boutons « vérifier la mise à jour »… |
| Inclure les entités de diagnostic | non | signal, LQI, tension, dernière vue… — **les batteries sont toujours gardées** |
| Intégrations à exclure | aucune | ex. `proxmoxve`, `sentinel`, `sentinel_report` : aucune de leurs entités n'est exportée |
| Masquer les adresses e-mail | oui | toute adresse présente dans un nom devient `[email]` |
| Analyser les packages | oui | liste les fichiers de packages, ce qu'ils créent et ce qu'ils citent qui n'existe plus |
| Un bouton d'export par pièce | oui | un bouton rangé dans chaque pièce, affiché par les tableaux de bord des pièces |
| Téléphone admin | prérempli si une autre intégration SDR en a déjà un | service `notify.mobile_app_*` ou entité `notify.*` (app Compagnon) prévenu quand une action est requise |

Le fichier indique dans `meta.filters` et `meta.counts.excluded` ce qui a été filtré : l'IA sait qu'une entité absente peut exister. Les entités désactivées ne sont jamais listées (seulement comptées).

Ordre de grandeur sur une installation réelle de 2 400 entités : **470 Ko → 170 Ko** (≈ 146k → 55k tokens) avec les filtres par défaut, **≈ 135 Ko** (≈ 42k tokens) en excluant en plus les intégrations de surveillance. Un export ciblé sur une pièce tient en quelques Ko.

Tout se modifie ensuite via *Configurer*.

## Utilisation

### Le panneau « Entity Brief » (le plus simple)

Dans la barre latérale, pour les administrateurs. Si d'autres intégrations SDR sont installées (Package Keeper, Partition Map…), Home Assistant propose, par une réparation, de les regrouper sous une seule entrée **Hub SDR** ; l'adresse `/entity-brief` reste valable. Aucun besoin de Samba :
1. **Générer** : l'inventaire complet, ou ciblé en choisissant des étages, pièces, étiquettes ou domaines.
2. **Télécharger** le fichier, puis le joindre à la conversation avec l'IA. Ça marche aussi depuis l'application Companion.
3. Ou **Copier** l'inventaire et le coller dans la conversation. Au-delà de 150 Ko, le panneau prévient : certaines IA refusent un collage aussi long, joindre le fichier est alors préférable.

**Après un export par pièce** (0.13.0), le panneau liste les automatisations de cette pièce, les indisponibles en tête :
- **Télécharger le YAML** de l'une d'elles, à joindre avec l'inventaire de la pièce. Sa configuration est lue par l'éditeur d'automatisation de Home Assistant, et le fichier commence par des consignes pour l'IA, en commentaires YAML : n'utiliser que les noms de l'inventaire, écrire en syntaxe actuelle, sans `!secret` ni adresse IP en dur. Rien n'est écrit sur le serveur : c'est le navigateur qui télécharge le fichier.
- Si Package Keeper est installé, un lien **Ouvrir dans Package Keeper** lui permet aussi de reprendre l'automatisation dans un package.
- Les automatisations **sans pièce** sont listées à part, avec un lien pour les ouvrir : donnez-leur une pièce vous-même (menu ⋮ → *Paramètres* → *Pièce*). Entity Brief ne modifie jamais une automatisation ni son entité.

Les packages cassés (qui citent des entités disparues) sont signalés dès la génération. Le fichier est écrit au même endroit que par les boutons ci-dessous.

### Boutons et action

- le bouton **Exporter l'inventaire** (son état indique la date du dernier export) ;
- un bouton **Exporter l'inventaire *Pièce*** dans chaque pièce, qui produit l'export ciblé de cette pièce (`entity_brief_salle_de_bain.yaml`). Il est rangé dans sa pièce : les tableaux de bord automatiques et celui des pièces l'affichent sans carte à ajouter. Les boutons suivent les pièces (création, renommage, suppression) ; un bouton déplacé à la main n'est jamais remis en place de force ;
- ou l'action `entity_brief.export`, qui renvoie le chemin et les compteurs.

Les actions `entity_brief.export` et `entity_brief.validate` sont réservées aux administrateurs. Les automatisations et les scripts peuvent toujours les appeler.

Export automatique chaque nuit :

```yaml
automation:
  - alias: Inventaire nocturne
    triggers:
      - trigger: time
        at: "03:00:00"
    actions:
      - action: entity_brief.export
```

Si un export échoue (dossier disparu, disque en lecture seule…), une **notification persistante** l'indique, et le téléphone admin est prévenu : sans cela, un export nocturne raté passerait inaperçu et l'IA travaillerait sur un inventaire périmé. Le dossier est aussi contrôlé à chaque démarrage. Une seule alerte par situation ; elle disparaît au premier export réussi.

### Export ciblé

Pour ne confier à l'IA que ce dont elle a besoin, l'action accepte une cible :

```yaml
action: entity_brief.export
data:
  areas: [salle_de_bain]      # pièces (area_id)
  floors: [etage]             # étages : toutes leurs pièces
  labels: [chauffage]         # étiquettes portées par l'entité ou son appareil
  domains: [climate]          # domaines d'entités
```

- Dans un même critère, une valeur suffit (`areas: [wc, couloir]` = l'une ou l'autre) ; entre critères, tous doivent être remplis (`areas` + `domains` = les thermostats de ces pièces).
- Le résultat va dans un **fichier séparé** nommé d'après la cible (`entity_brief_salle_de_bain.yaml`) : l'export complet n'est pas modifié.
- L'en-tête complet est conservé, et `meta.scope` indique à l'IA que l'inventaire est **partiel** : elle sait qu'une entité absente peut exister ailleurs, et qu'il faut l'export complet pour une catégorie entière ou pour repérer un conflit.
- Les packages qui créent ou citent une entité de la cible sont listés, ainsi que **tous les packages cassés** de l'installation : une sonde disparue ne peut plus être rattachée à une pièce, et un package cassé ne doit pas passer inaperçu dans un extrait.
- Une pièce, un étage ou une étiquette inconnus sont refusés avec la liste des valeurs possibles, plutôt que de produire un fichier vide.
- `write: false` n'écrit rien : l'inventaire est seulement renvoyé dans la réponse de l'action, à copier depuis les outils de développement.

Le débutant donne l'export complet ; l'utilisateur plus avancé choisit ce qu'il transmet.

### Action publique pour les autres intégrations

`entity_brief.export` est un **contrat public** entre les intégrations SDR : une intégration qui montre un problème rattaché à une pièce, un étage ou une étiquette peut proposer un bouton *Exporter l'inventaire de {pièce}* qui l'appelle. Ses champs sont `areas`, `floors`, `labels`, `domains`, `integrations` et `write`. Tout changement incompatible est annoncé dans le CHANGELOG et fait monter le numéro de version selon SemVer. Les autres intégrations ne détectent Entity Brief que par l'existence de cette action, jamais par ses données internes, et ne l'appellent qu'au clic d'un administrateur.

Puis, dans la conversation avec l'IA : *« Voici l'inventaire de ma maison. Écris un package qui passe tous les radiateurs de l'étage en eco quand plus personne n'est à la maison. »*

## Fichier des intégrations

À côté de l'inventaire, Entity Brief écrit **`entity_brief_integrations.yaml`** : une fiche d'identité par intégration installée, pour que l'IA sache **exactement quelle intégration** vous avez et où lire **son** code, au lieu de deviner par une recherche web qui peut confondre deux intégrations aux noms proches. Il sert aussi quand vous développez vos propres intégrations (telle intégration est-elle installée ? configurée ? quelles actions propose-t-elle ?).

Chaque fiche contient, et rien d'autre :
- **l'identité, tirée du manifest uniquement** : nom, version, native (`core`) ou personnalisée, type, classe IoT, documentation, suivi des bugs, auteurs ;
- **l'adresse de son code** : pour une intégration native, son dossier dans `home-assistant/core` à votre version de Home Assistant ; pour une personnalisée, le dépôt GitHub indiqué par son manifest ;
- **sa mise en place** : par l'interface (entrées, titres masqués comme dans l'inventaire, et leur état), en YAML, ou installée sans être configurée ;
- les **actions** qu'elle propose, avec leurs champs (les obligatoires à part) ;
- ses **réparations** ouvertes ;
- le **nombre d'entités actives** (elles sont déjà dans l'inventaire) et la liste complète des **entités désactivées** avec la raison (`user`, `integration`…), pour que l'IA propose d'en activer une plutôt qu'un contournement.

**Jamais** : les options ni les données des entrées de configuration (jetons, mots de passe, adresses), ni aucun état. Les intégrations écartées dans les options sont aussi laissées de côté.

Un **index** en tête donne la ligne où commence chaque fiche, et chaque fiche se termine par la ligne de l'index : une IA qui lit les fichiers elle-même va directement à la bonne fiche.

- **Quand** : réécrit avec chaque inventaire **complet** (bouton, export nocturne, action sans cible). Un inventaire ciblé n'y touche pas.
- **Ciblé** : dans le panneau, choisissez une ou plusieurs intégrations puis *Générer le fichier des intégrations* ; ou l'action avec `integrations: [zha]` (`entity_brief_integrations_zha.yaml`, rien d'autre n'est écrit). `integrations` ne se combine pas avec `areas`, `floors`, `labels` ni `domains`.
- L'en-tête de l'inventaire dit à l'IA de ne vous demander ce fichier **que** si la question porte sur une intégration.

## Cohabitation avec Watchman

[Watchman](https://github.com/dummylabs/thewatchman) parcourt les fichiers `.yaml` de `/config` et signale toute entité citée qui est introuvable, indisponible ou inconnue. Un export placé dans `/config` y ajouterait des centaines de faux positifs (boutons, scènes, synthèse vocale… sont normalement `unknown`).

- Par défaut sur HAOS, l'export va dans `/share` : Watchman ne le voit pas.
- Si vous choisissez un chemin dans `/config` et que Watchman est installé, une **réparation d'information** apparaît (*Paramètres → Système → Réparations*). Elle donne le motif à ajouter vous-même aux fichiers ignorés, dans les options de Watchman : `entity_brief*.yaml` (dans le dossier de l'export), qui couvre l'export complet et les exports ciblés. Autre solution : choisir un chemin hors de `/config`, comme `/share/entity_brief.yaml`.
- **Entity Brief ne modifie jamais la configuration de Watchman** : c'est celle d'une autre intégration, et son format lui appartient. Elle la lit seulement, pour retirer la réparation dès que l'export est couvert (au prochain export ou redémarrage).
- Pour ne pas la manquer parmi d'autres réparations, une **notification persistante** est créée, et, si vous avez choisi un **téléphone admin** dans les options, il reçoit une notification. Une seule fois par situation : pas de relance à chaque export ou redémarrage.
- Les brouillons à valider peuvent aussi aller dans `/share/ia/` (`path: /share/ia/brouillon.yaml`) pour la même raison.

## Vérifier ce que l'IA a écrit

L'action `entity_brief.validate` contrôle un YAML produit par une IA contre votre instance réelle. Deux façons de lui donner le YAML :

**1. Par fichier (recommandé).** Enregistrez la réponse de l'IA, par exemple dans `/config/ia/brouillon.yaml` (éditeur de fichiers, Samba…), puis dans *Outils de développement → Actions* :

```yaml
action: entity_brief.validate
data:
  path: ia/brouillon.yaml
```

Le chemin est relatif à `/config` (ou absolu dans `/share`). Seuls les fichiers `.yaml`/`.yml` sont acceptés, jamais `secrets.yaml`.

Le fichier contient **uniquement** le YAML de l'IA (`alias:`, `triggers:`, `actions:`…), pas l'appel `action: entity_brief.validate` ni de bloc `raw`. La réponse indique `entities_checked` et `actions_checked` : un YAML où rien n'a pu être vérifié est déclaré invalide plutôt que faussement correct.

**2. Par copier-coller.** Les outils de développement évaluent les templates `{{ … }}` *avant* d'appeler l'action : un YAML qui contient `{{ trigger.to_state.name }}` échoue avec `'trigger' is undefined`. Entourez-le d'un bloc `raw` :

```yaml
action: entity_brief.validate
data:
  yaml: |
    {% raw %}
    triggers:
      - trigger: numeric_state
        entity_id: sensor.0x30fb10fffe74e11b_battery
        below: 15
    actions:
      - action: notify.send_message
        target:
          entity_id: notify.iphone
        data:
          message: "{{ trigger.to_state.name }} : {{ trigger.to_state.state }} %"
    {% endraw %}
```

La réponse liste, sans rien modifier :

- **erreurs** : entité ou action inexistante, entité appelée comme une action (ex. `action: notify.mon_telephone` au lieu de `notify.send_message`) (y compris dans les templates `states('…')`), `preset_mode` / `option` / `hvac_mode` hors des valeurs permises (avec la liste correcte), `off` non quoté interprété comme booléen, `numeric_state` sur une entité non numérique (`group.*`, `binary_sensor`…) ;
- **avertissements** : entité désactivée, action appliquée à une entité d'un autre domaine, syntaxe ancienne (`platform:`, `service:`, `trigger:` au lieu de `triggers:`…), **mise à jour automatisée** (`update.install`, `hassio.addon_update`, OTA Zigbee2MQTT), avec un avertissement renforcé pour `update.install` sur `all` ou sans cible, et sans `backup: true`.

> **Mises à jour : toujours une décision humaine.** Beaucoup de tutoriels proposent d'installer les mises à jour automatiquement, la nuit. Une mise à jour peut casser une intégration, exiger une migration ou un redémarrage : elle doit être lancée à la main, quand on peut réagir. L'en-tête de l'inventaire demande à l'IA de ne fournir aucun YAML d'installation dans sa première réponse, de proposer une notification « mise à jour disponible » et d'attendre une confirmation explicite ; la validation le signale par un avertissement. Rien n'est interdit : la décision reste à l'occupant.

Ce que la validation ne peut pas voir : une liste incomplète (« toutes les piles » à qui il en manque) ou une logique discutable. Relisez quand même.

## Pour aller plus loin : appliquer les propositions de l'IA

Entity Brief est en lecture seule et le reste : il n'écrit jamais votre configuration. Pour enregistrer depuis un panneau les packages proposés par l'IA, avec un contrôle de configuration et un retour arrière automatique, il existe une intégration séparée et facultative : [Package Keeper](https://github.com/systemedomotiqueresilient/ha-package-keeper). C'est un **dépôt personnalisé, hors du catalogue par défaut** : il écrit des fichiers YAML dans votre dossier packages, ce que le catalogue n'accepte pas. Vous l'installez vous-même, par un lien, si vous le souhaitez ; Entity Brief fonctionne entièrement sans lui.

## Contenu du fichier

```yaml
meta:          # version HA, date, compteurs
floors:        # floor_id → nom, niveau
labels:        # label_id → nom
areas:         # area_id → appareils → entités (+ entités sans appareil)
  salon:
    name: Salon
    floor: rez_de_chaussee
    devices:
      - name: Radiateur salon
        manufacturer: NodOn
        integration: zha
        via: Coordinateur Zigbee   # passerelle : c'est là qu'on renomme ou supprime l'appareil
        entities:
          - id: climate.radiateur_salon
            hvac_modes: [heat, 'off']
            preset_modes: [comfort, eco, away, none]
unassigned:    # appareils / entités sans pièce
no_registry:   # entités YAML sans unique_id
packages:      # fichiers de packages : ce qu'ils créent, ce qu'ils citent qui a disparu
  derivee_wc:
    file: packages/derivee_wc.yaml
    description: Package : Dérivées WC        # première ligne de commentaire du fichier
    defines: [sensor.tdeg_wc_sonoff_package]
    missing: [sensor.0x00124b002a50b200_temperature]   # → package cassé
```

| Exporté | Jamais exporté |
|---|---|
| entity_id, nom, pièce, étage, étiquettes, alias | états courants, historique |
| appareil : nom, fabricant, modèle, intégration, passerelle (`via`) | coordonnées GPS, IP, attributs dynamiques |
| device_class, unité, state_class, catégorie | identifiants internes d'appareils |
| `options`, `hvac_modes`, `preset_modes`, `event_types`, min/max… | |

La liste blanche des attributs est dans [`const.py`](custom_components/entity_brief/const.py).

> ⚠️ Les **noms** sont exportés tels quels (pièces, appareils, calendriers…). Certaines intégrations de surveillance nomment leurs capteurs d'après le titre des comptes qu'elles surveillent : les adresses e-mail sont masquées dans les noms, mais un `entity_id` peut en contenir une forme « slugifiée » (il doit rester exact pour l'IA). Excluez ces intégrations si besoin, et relisez le fichier avant de le partager.

## Packages

Une IA ne répare que ce qu'on lui montre. Quand une sonde est remplacée, tous les packages qui la citent cassent en silence, et rien n'indique à l'IA qu'ils existent. La section `packages` les lui désigne : pour chaque fichier déclaré dans `homeassistant: packages:` (quel que soit le dossier, `!include_dir_named`, `!include_dir_merge_named` ou bloc direct), elle donne :

- `defines` : les entités que le fichier crée (inutile de les recréer ailleurs, source des doublons en `_2`) ;
- `missing` : les entités citées qui **n'existent plus** ;
- `disabled` : les entités citées mais désactivées ;
- `description` : la première ligne de commentaire du fichier.

Le **contenu des fichiers n'est jamais exporté**, seulement leur nom et des `entity_id`. Les fichiers sont lus en lecture seule avec le chargeur de Home Assistant ; les valeurs de `!secret` ne sortent jamais. Si `configuration.yaml` est illisible, la section est omise (`meta.packages_error`) sans bloquer l'export.

### Convention de nommage conseillée

Deux habitudes rendent cette section bien plus utile, à l'IA comme à vous :

1. **Un nom de fichier qui dit la pièce et la fonction** : `wc_derivees.yaml`, `appartement_temperature_moyenne.yaml` plutôt que `derivee_wc.yaml` ou `test2.yaml`.
2. **Une première ligne de commentaire** qui décrit le package, reprise telle quelle :

```yaml
# Package : WC — dérivées de température et d'humidité (sonde SNZB-02P)
sensor:
  - platform: derivative
    ...
```

## État de démarrage

Un export lancé pendant le démarrage de Home Assistant (par exemple par une automatisation déclenchée au démarrage) peut être incomplet : entités YAML sans `unique_id` pas encore créées, quelques valeurs absentes. Il est marqué `meta.ha_state: starting`, et l'en-tête demande à l'IA de le signaler.

## Téléphone admin

Entity Brief partage une convention avec les autres intégrations SDR (Sentinel Report, Deferred Restart, Partition Map…) : chacune crée sa propre entité **Téléphone admin** (capteur de diagnostic) qui indique où elle envoie ses alertes.

- **À l'installation**, le champ est prérempli avec le téléphone déjà choisi dans une autre intégration SDR. S'il y en a plusieurs différents, ils sont proposés au choix. S'il n'y en a aucun, ce sont les téléphones de l'application Companion qui sont proposés.
- **La valeur est copiée dans Entity Brief.** Supprimer l'intégration qui l'avait proposée ne la fait pas perdre, et vous pouvez la changer à tout moment via *Configurer*.
- **Lecture seule** : Entity Brief lit l'entité des autres intégrations, mais n'y écrit jamais.
- **Mise à jour depuis la 0.8.x** : le « téléphone à prévenir » déjà réglé est repris automatiquement, sans rien ressaisir.

## Hub SDR

Quand plusieurs intégrations SDR sont installées, Home Assistant propose, par une réparation, de regrouper leurs panneaux sous une seule entrée **Hub SDR** du menu. Entity Brief y a alors sa propre page (l'adresse `/entity-brief` continue de fonctionner), avec une page **Compléments** qui propose Package Keeper.

## Suppression

1. *Paramètres → Appareils et services → Entity Brief → ⋮ → Supprimer*. Les boutons, le capteur et le panneau disparaissent ; les réparations et notifications d'Entity Brief sont retirées.
2. Désinstallez-la depuis le Marketplace (ou supprimez `custom_components/entity_brief`), puis redémarrez Home Assistant.
3. Les fichiers d'export (`entity_brief*.yaml`, dans `/share` par défaut) vous appartiennent : supprimez-les si vous n'en avez plus besoin. Entity Brief n'a rien écrit d'autre.

## Développement

```bash
pip install -r requirements_test.txt
pytest --cov
ruff check custom_components/ tests/
python tools/iqs_check.py custom_components/entity_brief
```

Publier une version : mettre le numéro dans `manifest.json`, `const.py`, `VERSION` et le panneau, puis créer une release GitHub au tag `vX.Y.Z` du même numéro. Le workflow `release.yml` vérifie que le tag correspond à `manifest.json` et joint `entity_brief.zip`.

## Contribuer

Les issues sont bienvenues. Les pull requests seulement après l'accord explicite du mainteneur dans une issue : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT — voir [LICENSE](LICENSE).
