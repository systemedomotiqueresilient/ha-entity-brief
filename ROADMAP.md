# Feuille de route

## Fait
- **0.12.5** : aucun accès disque sur la boucle d'événements (garde dans les tests), socle hub_sdr 0.3.2 sans rechargement automatique, plus d'innerHTML.
- **0.12.4** : syntaxe ancienne signalée seulement dans son contexte (mêmes règles que « Moderniser » de Package Keeper).
- **0.12.3** : lien « Fiche de l'intégration » vers le site SDR, socle hub_sdr 0.3.1, zip à chaque push et contrôle des topics.
- **0.12.2** : Package Keeper présenté comme dépôt personnalisé, hors catalogue (page Compléments, README).
- **0.12.0** : fichier des intégrations (`entity_brief_integrations.yaml`), complet et ciblé, dans le panneau et par l'action. 0.12.1 : plateformes YAML et clé des réparations.
- **Catalogue du Marketplace** : Entity Brief y est inscrite depuis le 2026-11-29 (hacs/default #15170).
- **0.11.0** : Entity Inventory devient Entity Brief (domaine `entity_brief`), reprise des réglages de l'ancienne intégration.
- **0.10.1** : brique du Hub SDR (socle hub_sdr 0.1.4), textes du panneau élargis (scripts, scènes, blueprints, packages).
- **0.10.0**, panneau latéral : générer (complet ou ciblé), télécharger, copier, packages cassés signalés.
- **0.9.0**, convention « Téléphone admin » :
  - module commun `admin_phone.py` 1.1.0 ;
  - migration 1.1 → 1.2 ;
  - consigne d'initiative resserrée ;
  - clés `example` ignorées par le scanner.

## Prochaines versions
- **Suivre les évolutions du module `admin_phone`.** Entity Brief est l'intégration désignée pour publier les nouvelles versions dans `ha-sdr`, puis les recopier.

## Intégrations liées
- **Package Keeper**, dépôt `ha-package-keeper`, domaine `package_keeper` : une intégration séparée qui écrit les packages proposés par une IA, avec un panneau réservé aux administrateurs. Entity Brief reste en lecture seule.
- **Sentinel Report, Deferred Restart et Partition Map** : elles reprennent `admin_phone.py` depuis `ha-sdr`.

## Idées
- Hors-série Substack « Local first ne veut pas dire confidentiel ».
