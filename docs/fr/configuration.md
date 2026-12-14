# Configuration et options

🇬🇧 [English version](../en/configuration.md)

## Ajouter une application

| Champ | Description |
|---|---|
| Application | Prowlarr, Sonarr ou Radarr. |
| URL | Adresse de l'application avec son port et sa base d'URL éventuelle, par exemple `http://192.0.2.10:9696` (Prowlarr) `http://192.0.2.10:8989` (Sonarr) ou `http://192.0.2.10:7878` (Radarr). |
| Clé d'API | Dans l'application : **Settings → General → Security → API Key**. |
| Vérifier le certificat SSL | À désactiver seulement pour un certificat auto-signé. |

HAarr lit `/system/status` pour vérifier l'adresse avant d'enregistrer. Erreurs possibles :

- **Impossible de joindre l'application** : mauvaise adresse ou mauvais port, ou application arrêtée.
- **La clé d'API a été refusée** : recopiez la clé depuis l'application.
- **L'adresse ne répond pas comme l'application choisie** : mauvais type d'application,
  port ou base d'URL (par exemple une adresse Sonarr choisie comme Prowlarr).
- **Cette version est trop ancienne** : Prowlarr 1.0, Sonarr 4.0 et Radarr 5.0 au minimum.

Une entrée est créée par application ; son nom est le nom d'instance réglé dans l'application.

## Changer l'adresse ou la clé

- **Reconfigurer** (menu de l'entrée **⋮ → Reconfigurer**) : changer l'URL, la clé
  d'API (laisser vide pour garder l'actuelle) ou la vérification du certificat.
- **Réauthentification** : quand l'application refuse la clé, Home Assistant affiche
  une notification qui demande la nouvelle clé.

## Options

Menu de l'entrée **Configurer**. L'enregistrement recharge l'entrée.

### Toutes les applications

| Option | Par défaut | Description |
|---|---|---|
| Rafraîchissement de l'état et de la santé | 15 min | Version, contrôles de santé et, pour Prowlarr, les indexeurs actifs et en échec ; pour Sonarr et Radarr, les épisodes recherchés ou films manquants, la file d'attente, la bibliothèque et l'espace libre. |
| Délai avant alerte d'indexeur en échec | 3 jours | Les applications signalent un indexeur en échec au bout de quelques heures. HAarr n'active le capteur de santé et ne crée une réparation qu'après ce nombre de jours d'échec continu (0 : tout de suite). |
| Contrôles de santé ignorés | `AllowedHostsCheck` | Contrôles de santé (par nom de source) qui n'activent jamais le capteur de santé et ne créent pas de réparation. Ils restent listés dans l'attribut `messages`. |

### Prowlarr

| Option | Par défaut | Description |
|---|---|---|
| Rafraîchissement des indexeurs non ajoutés | 24 h | La liste de toutes les définitions d'indexeurs est volumineuse : une fois par jour suffit. Le bouton **Relire** la lit tout de suite. |
| Langues | `fr`, `en` | Garder les définitions dont la langue commence par l'un de ces codes (`fr` correspond à `fr-FR`). Vide : toutes les langues. |
| Exclure les indexeurs adultes | oui | Écarter les définitions ayant une catégorie entre 6000 et 6999. |
| Inclure les indexeurs semi-privés | non | Lister aussi les définitions semi-privées. |

### Sonarr et Radarr

| Option | Par défaut | Description |
|---|---|---|
| Rafraîchissement du calendrier | 60 min | Séries et épisodes, ou films et sorties à venir. |
| Horizon des sorties à venir | 183 jours | Environ 6 mois. |
| Période des épisodes ou sorties à venir | 1 jour | Jours comptés par le capteur **Épisodes à venir** (Sonarr) ou **Sorties à venir** (Radarr), à partir d'aujourd'hui. |
| Éléments gardés dans les listes | 100 | Nombre maximal d'éléments dans chaque attribut de liste (à venir, recherchés ou manquants, file d'attente). |
