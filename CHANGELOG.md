# Changelog

All notable changes to HAarr, in English and French. Each section is added by the release workflow from the notes of the merged pull request.

Toutes les évolutions notables de HAarr, en anglais et en français. Chaque section est ajoutée par le workflow de release à partir des notes de la pull request fusionnée.

<!-- releases -->

## [1.0.0] - 2026-12-14

### English

#### New features
- **HAarr 1.0**: Prowlarr, Sonarr and Radarr in Home Assistant, configured from the UI, with sensors, calendars, buttons, actions, events, repairs and a built-in Lovelace card, in English and French. Same features as 0.5.0; this release marks the integration as stable.
- Documentation reviewed for Radarr: configuration (application choice, example address), installation, actions, card example, FAQ and new Radarr dashboard examples (upcoming movies, missing movies, calendar).

#### Bug fixes
- Option descriptions now mention Sonarr and Radarr where they apply (status refresh, items kept in the lists).
- French: the Sonarr button is now named "Rechercher les épisodes manquants", like in English; one error message used the informal form. Entity ids do not change.

#### Breaking changes
None.

### Français

#### Nouveautés
- **HAarr 1.0** : Prowlarr, Sonarr et Radarr dans Home Assistant, configurés depuis l'interface, avec capteurs, calendriers, boutons, actions, événements, réparations et une carte Lovelace intégrée, en anglais et en français. Mêmes fonctions que la 0.5.0 ; cette version marque l'intégration comme stable.
- Documentation relue pour Radarr : configuration (choix de l'application, adresse d'exemple), installation, actions, exemple de carte, FAQ et nouveaux exemples de tableau de bord Radarr (films à venir, films manquants, calendrier).

#### Corrections
- Les descriptions des options mentionnent Sonarr et Radarr là où elles s'appliquent (rafraîchissement de l'état, éléments gardés dans les listes).
- Français : le bouton Sonarr s'appelle maintenant « Rechercher les épisodes manquants », comme en anglais ; un message d'erreur tutoyait. Les identifiants d'entité ne changent pas.

#### Changements cassants
Aucun.

## [0.5.0] - 2026-12-14

### English

#### New features
- **Radarr support** (Radarr 5.0 or later): add it like Prowlarr and Sonarr, by choosing **Radarr** when adding HAarr.
- Radarr sensors: upcoming movies (next release in cinemas, digital or physical, over the horizon), upcoming releases, missing movies (monitored, released, without a file), queue with progress, number of movies, and free space of each root folder (disabled by default).
- Radarr calendar **Releases**: one all-day event per release of a monitored movie.
- Radarr buttons: search missing movies, RSS sync, refresh.
- `haarr.run_command` accepts the Radarr commands `missing_movies_search`, `movies_search`, `refresh_movie`, `rescan_movie`, `rss_sync`, `backup` and `check_health`, with a new `movie_id` field.
- `haarr.get_upcoming` also reads the Radarr calendar (movies and releases).
- The `haarr_download_completed` event is also fired when a Radarr download is imported (`movie`, `year`, `release`).
- The card has a Radarr tab: upcoming movies with posters, downloads, missing movies, health and free space.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- **Prise en charge de Radarr** (Radarr 5.0 ou plus récent) : il s'ajoute comme Prowlarr et Sonarr, en choisissant **Radarr** à l'ajout de HAarr.
- Capteurs Radarr : films à venir (prochaine sortie au cinéma, en numérique ou en physique, sur l'horizon), sorties à venir, films manquants (surveillés, sortis, sans fichier), file d'attente avec l'avancement, nombre de films, et espace libre de chaque dossier racine (désactivé par défaut).
- Calendrier Radarr **Sorties** : un événement sur la journée par sortie d'un film surveillé.
- Boutons Radarr : rechercher les films manquants, synchro RSS, relire.
- `haarr.run_command` accepte les commandes Radarr `missing_movies_search`, `movies_search`, `refresh_movie`, `rescan_movie`, `rss_sync`, `backup` et `check_health`, avec un nouveau champ `movie_id`.
- `haarr.get_upcoming` lit aussi le calendrier Radarr (films et sorties).
- L'événement `haarr_download_completed` est aussi déclenché quand un téléchargement Radarr est importé (`movie`, `year`, `release`).
- La carte a un onglet Radarr : films à venir avec affiches, téléchargements, films manquants, santé et espace libre.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.4.0] - 2026-12-14

### English

#### New features
- Add a public indexer to Prowlarr from the card: administrators get an **Add** button on each row of the "public indexers not added" list. It asks for confirmation, then shows whether Prowlarr accepted the indexer.
- New action `haarr.add_indexer` (admin users only): adds a public indexer from its Prowlarr definition with its default settings (enabled, first site address, first sync profile). Prowlarr tests the indexer before saving it; on failure nothing is added and the action returns Prowlarr's message. Private and semi-private indexers are refused.
- The unadded indexers list now gives each indexer's `definition_name`.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Ajout d'un indexeur public à Prowlarr depuis la carte : les administrateurs ont un bouton **Ajouter** sur chaque ligne de la liste « indexeurs publics non ajoutés ». Il demande une confirmation, puis affiche si Prowlarr a accepté l'indexeur.
- Nouvelle action `haarr.add_indexer` (administrateurs seulement) : ajoute un indexeur public depuis sa définition Prowlarr avec ses réglages par défaut (activé, première adresse du site, premier profil de synchronisation). Prowlarr teste l'indexeur avant de l'enregistrer ; en cas d'échec rien n'est ajouté et l'action renvoie le message de Prowlarr. Les indexeurs privés et semi-privés sont refusés.
- La liste des indexeurs non ajoutés donne maintenant le `definition_name` de chaque indexeur.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.3.0] - 2026-12-14

### English

#### New features
- Prowlarr: **Synchronised applications** sensor (attribute `applications`: name, type, sync level).
- Prowlarr: **statistics** sensors, disabled by default: queries, grabs, failed queries, failed grabs and average response time (per-indexer details in the `indexers` attribute of Queries).
- Sonarr: **free space** sensors per root folder, in GB and in %, disabled by default.
- Action **`haarr.run_command`**: starts a task from a list of allowed commands per application (Sonarr series commands take a `series_id`). Optional response with the command id and status.
- Action **`haarr.test_indexers`** (Prowlarr): tests every indexer and returns the ones that failed.
- **Events**: `haarr_new_public_indexer`, `haarr_indexer_failed`, `haarr_health_issue` and `haarr_download_completed` (an item leaves the Sonarr queue and its episode is imported). Nothing is fired on the first refresh.
- Documentation of the events, actions and new entities in English and French.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Prowlarr : capteur **Applications synchronisées** (attribut `applications` : nom, type, niveau de synchronisation).
- Prowlarr : capteurs de **statistiques**, désactivés par défaut : requêtes, récupérations, requêtes en échec, récupérations en échec et temps de réponse moyen (détail par indexeur dans l'attribut `indexers` de Requêtes).
- Sonarr : capteurs d'**espace libre** par dossier racine, en Go et en %, désactivés par défaut.
- Action **`haarr.run_command`** : lance une tâche parmi une liste de commandes autorisées par application (les commandes Sonarr sur une série prennent un `series_id`). Réponse facultative avec l'identifiant et l'état de la commande.
- Action **`haarr.test_indexers`** (Prowlarr) : teste tous les indexeurs et renvoie ceux en échec.
- **Événements** : `haarr_new_public_indexer`, `haarr_indexer_failed`, `haarr_health_issue` et `haarr_download_completed` (un élément quitte la file Sonarr et son épisode est importé). Rien n'est déclenché à la première lecture.
- Documentation des événements, des actions et des nouvelles entités en anglais et en français.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.2.1] - 2026-12-14

### English

#### New features
None.

#### Bug fixes
- Sonarr no longer stays in "setup retry" after updating to 0.2.0 when Sonarr refuses one of the optional endpoints: free space (`/rootfolder`, `/diskspace`) or indexer status (`/indexerstatus`, read when Sonarr reports failing indexers). The card then simply shows no free space, and indexer failure alerts behave as when the dates are unknown. A refused API key still asks for a new one.

#### Breaking changes
None.

### Français

#### Nouveautés
Aucune.

#### Corrections
- Sonarr ne reste plus en « nouvelle tentative de configuration » après la mise à jour en 0.2.0 quand Sonarr refuse un des appels facultatifs : espace libre (`/rootfolder`, `/diskspace`) ou état des indexeurs (`/indexerstatus`, lu quand Sonarr signale des indexeurs en échec). La carte n'affiche alors simplement pas l'espace libre, et les alertes d'indexeurs en échec se comportent comme lorsque les dates sont inconnues. Une clé d'API refusée demande toujours une nouvelle clé.

#### Changements cassants
Aucun.

## [0.2.0] - 2026-12-14

### English

#### New features
- **HAarr Lovelace card** (`custom:haarr-card`), served and loaded by the integration itself: no Lovelace resource to add, and a versioned address so browsers pick up each new version. It appears in **Add card** with a full visual editor.
- One tab per application (`entries`, or `entry` for one). Prowlarr: active / failing / health pills, failing indexers, public indexers not added (language, protocol, site link), **Test all** and **Refresh** buttons. Sonarr: upcoming series with posters, next episode, relative date and announced count; downloads with progress bars and time left; missing episodes by series with a **Search** button; **RSS sync** and **Refresh** buttons.
- Health messages with a link to the application's help, and free space of each Sonarr root folder.
- Options: `title`, `sections` (choice and order), `max_items`, `show_posters`. English and French texts, Home Assistant theme and dark mode, mobile layout.
- Websocket commands `haarr/entries` and `haarr/card_data`: complete lists for the card, without large state attributes.
- Documentation of the card in English and French.

#### Bug fixes
None.

#### Breaking changes
None. HAarr now depends on the `http` and `websocket_api` integrations (always present in Home Assistant).

### Français

#### Nouveautés
- **Carte Lovelace HAarr** (`custom:haarr-card`), servie et chargée par l'intégration elle-même : aucune ressource Lovelace à ajouter, et une adresse versionnée pour que les navigateurs prennent chaque nouvelle version. Elle apparaît dans **Ajouter une carte**, avec un éditeur visuel complet.
- Un onglet par application (`entries`, ou `entry` pour une seule). Prowlarr : pastilles actifs / en échec / santé, indexeurs en échec, indexeurs publics non ajoutés (langue, protocole, lien du site), boutons **Tester tous** et **Relire**. Sonarr : séries à venir avec affiches, prochain épisode, date relative et nombre annoncé ; téléchargements avec barres d'avancement et temps restant ; épisodes manquants par série avec un bouton **Rechercher** ; boutons **Synchro RSS** et **Relire**.
- Messages de santé avec un lien vers l'aide de l'application, et espace libre de chaque dossier racine Sonarr.
- Options : `title`, `sections` (choix et ordre), `max_items`, `show_posters`. Textes en anglais et en français, thème Home Assistant et mode sombre, affichage mobile.
- Commandes websocket `haarr/entries` et `haarr/card_data` : listes complètes pour la carte, sans gros attributs d'état.
- Documentation de la carte en anglais et en français.

#### Corrections
Aucune.

#### Changements cassants
Aucun. HAarr dépend maintenant des intégrations `http` et `websocket_api` (toujours présentes dans Home Assistant).

## [0.1.1] - 2026-12-14

### English

#### New features
- Option **Indexer failure delay** (3 days by default, 0 for at once): an indexer failure reported by Prowlarr or Sonarr only turns the Health sensor on and raises a repair once an indexer has kept failing for that long.
- Option **Ignored health checks** (Allowed Hosts by default): those checks never turn the Health sensor on nor raise a repair. Every message stays in the `messages` attribute.

#### Bug fixes
None.

#### Breaking changes
- The Allowed Hosts check no longer raises a repair by default; remove it from the ignored checks to get it back.

### Français

#### Nouveautés
- Option **Délai avant alerte d'indexeur en échec** (3 jours par défaut, 0 pour tout de suite) : un indexeur en échec signalé par Prowlarr ou Sonarr n'active le capteur Santé et ne crée une réparation qu'après ce délai d'échec continu.
- Option **Contrôles de santé ignorés** (Allowed Hosts par défaut) : ces contrôles n'activent jamais le capteur Santé et ne créent pas de réparation. Tous les messages restent dans l'attribut `messages`.

#### Corrections
Aucune.

#### Changements cassants
- Le contrôle Allowed Hosts ne crée plus de réparation par défaut ; retirez-le des contrôles ignorés pour le retrouver.

## [0.1.0] - 2026-12-14

### English

#### New features
- First testable release: Prowlarr (unadded public indexers, active and failing indexers, health, buttons, action) and Sonarr (upcoming series and episodes, wanted, queue, series, calendar, health, buttons, action).
- Documentation in English and French: installation, configuration and options, entities, actions with YAML examples, dashboard examples, troubleshooting and FAQ.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Première version testable : Prowlarr (indexeurs publics non ajoutés, indexeurs actifs et en échec, santé, boutons, action) et Sonarr (séries et épisodes à venir, recherchés, file d'attente, séries, calendrier, santé, boutons, action).
- Documentation en anglais et en français : installation, configuration et options, entités, actions avec exemples YAML, exemples de tableaux de bord, dépannage et FAQ.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.0.4] - 2026-12-14

### English

#### New features
- Sonarr sensor **Upcoming series**: number of series with episodes announced over the horizon (183 days by default). Attribute `series`: `series`, `next_episode` (SxxEyy), `title`, `date` (local date), `episodes` (announced count), sorted by date.
- Sonarr sensors **Upcoming episodes** (today and the following days, 1 day by default), **Wanted episodes** (attribute `series`: `series`, `missing`, `episodes`), **Queue** (attribute `items`: `series`, `episode`, `title`, `progress` %, `time_left`, `estimated_completion`, `status`) and **Series**.
- Calendar **Episodes**: one event per episode, titled "Series SxxEyy - Episode title".
- Buttons **Search missing episodes** and **RSS sync**.
- Action `haarr.get_upcoming`: reads the calendar now and returns the upcoming series and episodes over a chosen number of days.
- Sonarr options: calendar refresh (1 h), upcoming series horizon, upcoming episodes period, items kept in the lists (100).
- Count sensors have a translated unit (indexers, series, episodes, items).

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Capteur Sonarr **Séries à venir** : nombre de séries ayant des épisodes annoncés sur l'horizon (183 jours par défaut). Attribut `series` : `series`, `next_episode` (SxxEyy), `title`, `date` (date locale), `episodes` (nombre annoncé), trié par date.
- Capteurs Sonarr **Épisodes à venir** (aujourd'hui et les jours suivants, 1 jour par défaut), **Épisodes recherchés** (attribut `series` : `series`, `missing`, `episodes`), **File d'attente** (attribut `items` : `series`, `episode`, `title`, `progress` en %, `time_left`, `estimated_completion`, `status`) et **Séries**.
- Calendrier **Épisodes** : un événement par épisode, titré « Série SxxEyy - Titre de l'épisode ».
- Boutons **Rechercher les manquants** et **Synchro RSS**.
- Action `haarr.get_upcoming` : lit le calendrier tout de suite et renvoie les séries et épisodes à venir sur un nombre de jours choisi.
- Options Sonarr : rafraîchissement du calendrier (1 h), horizon des séries à venir, période des épisodes à venir, éléments gardés dans les listes (100).
- Les capteurs de comptage ont une unité traduite (indexeurs, séries, épisodes, éléments).

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.0.3] - 2026-12-14

### English

#### New features
- Prowlarr sensor **Public indexers not added**: the indexer definitions that are public, not added yet (compared on definition and name), in the chosen languages (French and English by default), with a site address and without adult category. Attribute `indexers`: `name`, `url`, `language`, `protocol`, `privacy`, sorted by name.
- Prowlarr sensors **Active indexers** and **Failing indexers** (attribute `indexers`: name, disabled until, most recent and first failure).
- Buttons **Refresh**, **Test all indexers** and **Sync applications**.
- Action `haarr.get_unadded_indexers`: reads Prowlarr now and returns the list, with filters (languages, adult, semi-private) that can be changed per call.
- Prowlarr options: refresh of the unadded indexers (24 h by default), languages, exclude adult indexers, include semi-private indexers.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Capteur Prowlarr **Indexeurs publics non ajoutés** : les définitions d'indexeurs publiques, pas encore ajoutées (comparaison sur la définition et le nom), dans les langues choisies (français et anglais par défaut), avec une adresse de site et sans catégorie adulte. Attribut `indexers` : `name`, `url`, `language`, `protocol`, `privacy`, trié par nom.
- Capteurs Prowlarr **Indexeurs actifs** et **Indexeurs en échec** (attribut `indexers` : nom, désactivé jusqu'à, premier et dernier échec).
- Boutons **Relire**, **Tester tous les indexeurs** et **Synchroniser les applications**.
- Action `haarr.get_unadded_indexers` : lit Prowlarr tout de suite et renvoie la liste, avec des filtres (langues, adulte, semi-privés) modifiables à chaque appel.
- Options Prowlarr : fréquence des indexeurs non ajoutés (24 h par défaut), langues, exclure les indexeurs adultes, inclure les semi-privés.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.0.2] - 2026-12-14

### English

#### New features
- Add Prowlarr or Sonarr from the UI (config flow): application type, URL, API key, certificate check. Errors are translated: unreachable, API key refused, wrong application, version too old (Prowlarr 1.0, Sonarr 4.0).
- Re-authentication when the API key is refused, and reconfiguration (address, key, certificate check).
- One device per application, with a Health binary sensor (problem class, messages as attribute) and a Version diagnostic sensor.
- One Home Assistant repair per warning or error reported by the application, with its help link; the repair disappears once the problem is solved.
- Option: status and health refresh interval (15 min by default).
- Diagnostics with the API key, the URL and the local paths redacted.
- Original icon and logo.

#### Bug fixes
None.

#### Breaking changes
None.

### Français

#### Nouveautés
- Ajout de Prowlarr ou de Sonarr depuis l'interface : type d'application, URL, clé d'API, vérification du certificat. Erreurs traduites : injoignable, clé refusée, mauvaise application, version trop ancienne (Prowlarr 1.0, Sonarr 4.0).
- Réauthentification quand la clé d'API est refusée, et reconfiguration (adresse, clé, vérification du certificat).
- Un appareil par application, avec un capteur binaire Santé (classe problème, messages en attribut) et un capteur de diagnostic Version.
- Une réparation Home Assistant par avertissement ou erreur signalé par l'application, avec son lien d'aide ; elle disparaît une fois le problème résolu.
- Option : fréquence de lecture de l'état et de la santé (15 min par défaut).
- Diagnostics avec la clé d'API, l'URL et les chemins locaux masqués.
- Icône et logo originaux.

#### Corrections
Aucune.

#### Changements cassants
Aucun.

## [0.0.1] - 2026-12-14

### English

#### New features
- Repository skeleton for the `haarr` integration (manifest, HACS metadata, English and French translations).
- CI: Ruff, pytest, hassfest, HACS validation, translation keys check.
- Pull request checks: bilingual release notes, version bump, no links to Claude conversations.
- Every merged pull request is released automatically, with `haarr.zip` and an updated `CHANGELOG.md`.

### Français

#### Nouveautés
- Squelette du dépôt pour l'intégration `haarr` (manifeste, métadonnées HACS, traductions anglaise et française).
- CI : Ruff, pytest, hassfest, validation HACS, vérification des clés de traduction.
- Contrôles des pull requests : notes de version bilingues, montée de version, aucun lien vers une conversation Claude.
- Chaque pull request fusionnée est publiée automatiquement, avec `haarr.zip` et un `CHANGELOG.md` mis à jour.
