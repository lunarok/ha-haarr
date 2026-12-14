# HAarr

🇬🇧 [Read in English](README.md)

<img src="docs/brand/icon.svg" alt="Icône HAarr" width="96" align="right">

Intégration personnalisée Home Assistant pour les applications *arr : **Prowlarr**,
**Sonarr** et **Radarr** aujourd'hui, conçue pour accueillir ensuite Lidarr et Readarr.

HAarr n'est ni affiliée aux projets Servarr, ni approuvée par eux.

## Ce qu'elle apporte

**Prowlarr**

- Les indexeurs publics pas encore ajoutés (filtrés par langue, sans catégorie
  adulte), avec le lien de leur site : pratique pour repérer un nouvel indexeur.
- Les indexeurs actifs et ceux désactivés après des échecs.
- La santé de l'application, avec une réparation Home Assistant par problème signalé.
- Boutons : relire, tester tous les indexeurs, synchroniser les applications.
- Les applications synchronisées, et les statistiques de requêtes, récupérations et
  échecs (désactivées par défaut).
- Actions `haarr.get_unadded_indexers` (filtres à chaque appel), `haarr.test_indexers`
  et `haarr.add_indexer` (ajout d'un indexeur public, aussi depuis la carte).

**Sonarr**

- Les séries à venir sur 6 mois : prochain épisode, date et nombre d'épisodes
  annoncés pour chaque série.
- Épisodes à venir, épisodes recherchés (manquants) groupés par série, file
  d'attente avec l'avancement, nombre de séries, calendrier des épisodes.
- Santé avec réparations, boutons pour rechercher les manquants et lancer la synchro RSS.
- L'espace libre de chaque dossier racine (désactivé par défaut).
- Action `haarr.get_upcoming`.

**Radarr**

- Les films à venir sur 6 mois avec leur prochaine sortie (cinéma, numérique ou
  physique), sorties à venir, films manquants, file d'attente avec l'avancement,
  nombre de films, calendrier des sorties.
- Santé avec réparations, boutons pour rechercher les films manquants et lancer la
  synchro RSS.
- L'espace libre de chaque dossier racine (désactivé par défaut).
- Action `haarr.get_upcoming`.

**Toutes** : action `haarr.run_command` (commandes autorisées seulement) et
événements pour les nouveaux indexeurs publics, les indexeurs en échec, les
problèmes de santé et les téléchargements terminés.

**Carte Lovelace**

- Une carte intégrée avec un onglet par application : indexeurs, indexeurs publics
  non ajoutés, séries et films à venir avec affiches, téléchargements, épisodes et
  films manquants, santé et espace libre. Rien à installer : cherchez **HAarr** dans **Ajouter une
  carte**.

Tout se configure depuis l'interface, et tous les textes existent en anglais et en
français.

## Prérequis

- Home Assistant 2026.10 ou plus récent.
- Prowlarr 1.0 ou plus récent, Sonarr 4.0 ou plus récent, Radarr 5.0 ou plus récent,
  et leur clé d'API.

## Installation (HACS)

1. Dans HACS, ajoutez `https://github.com/lunarok/ha-haarr` comme dépôt personnalisé
   de type *Intégration*.
2. Installez **HAarr** et redémarrez Home Assistant.
3. **Paramètres → Appareils et services → Ajouter une intégration → HAarr**, une fois
   par application.

## Documentation

- [Installation](docs/fr/installation.md)
- [Configuration et options](docs/fr/configuration.md)
- [Entités](docs/fr/entities.md)
- [Actions](docs/fr/actions.md)
- [Événements](docs/fr/events.md)
- [La carte HAarr](docs/fr/card.md)
- [Exemples de tableaux de bord](docs/fr/dashboards.md)
- [Dépannage et FAQ](docs/fr/troubleshooting.md)

## Contribuer

Chaque pull request fusionnée produit une version. Montez la version dans
`custom_components/haarr/manifest.json` et remplissez les notes de version en anglais
et en français du modèle de pull request. Les règles du projet sont dans
[CLAUDE.md](CLAUDE.md).

## Licence

GPL-3.0, voir [LICENSE](LICENSE).
