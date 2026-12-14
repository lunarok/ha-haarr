# Actions

🇬🇧 [English version](../en/actions.md)

Les actions `get_*` renvoient des données, et les autres peuvent renvoyer leur
résultat : utilisez `response_variable`.
`config_entry_id` est l'entrée de l'application : choisissez-la dans l'éditeur d'action.

## `haarr.get_unadded_indexers` (Prowlarr)

Lit Prowlarr tout de suite et renvoie les indexeurs publics pas encore ajoutés. Les
champs omis reprennent les options de l'entrée.

| Champ | Description |
|---|---|
| `config_entry_id` | L'entrée Prowlarr. |
| `languages` | Codes de langue, par exemple `["fr", "en"]` ; `[]` pour toutes les langues. |
| `exclude_adult` | Écarter les indexeurs adultes. |
| `include_semi_private` | Lister aussi les indexeurs semi-privés. |

```yaml
action: haarr.get_unadded_indexers
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  languages: [fr]
response_variable: resultat
# resultat : {count: 2, indexers: [{name, definition_name, url, language, protocol, privacy}, ...]}
```

Être prévenu quand un nouvel indexeur public apparaît :

```yaml
triggers:
  - trigger: state
    entity_id: sensor.prowlarr_indexeurs_publics_non_ajoutes
conditions:
  - "{{ trigger.to_state.state | int(0) > trigger.from_state.state | int(0) }}"
actions:
  - action: notify.notify
    data:
      message: >-
        {{ trigger.to_state.state }} indexeurs publics non ajoutés :
        {{ state_attr(trigger.entity_id, 'indexers') | map(attribute='name') | join(', ') }}
```

## `haarr.get_upcoming` (Sonarr, Radarr)

Lit le calendrier Sonarr à partir de maintenant, ou le calendrier Radarr à partir
d'aujourd'hui, sur un nombre de jours.

| Champ | Description |
|---|---|
| `config_entry_id` | L'entrée Sonarr ou Radarr. |
| `days` | Jours à lire (1 à 730). Par défaut : l'horizon des options (183). |

```yaml
action: haarr.get_upcoming
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  days: 7
response_variable: a_venir
# a_venir : {count, series: [{series, next_episode, title, date, episodes}],
#            episodes: [{series, episode, title, air_date, has_file}]}
# avec Radarr : {count, movies: [{title, year, release_type, date}],
#                releases: [{title, year, release_type, date, has_file}]}
```

## `haarr.run_command`

Lance une tâche dans l'application. Seules les commandes de cette liste sont
acceptées ; toute autre est refusée.

| Application | Commandes |
|---|---|
| Prowlarr | `application_indexer_sync`, `backup`, `check_health` |
| Sonarr | `backup`, `check_health`, `missing_episode_search`, `refresh_series`, `rescan_series`, `rss_sync`, `series_search` |
| Radarr | `backup`, `check_health`, `missing_movies_search`, `movies_search`, `refresh_movie`, `rescan_movie`, `rss_sync` |

| Champ | Description |
|---|---|
| `config_entry_id` | L'entrée HAarr. |
| `command` | La commande. |
| `series_id` | Identifiant Sonarr de la série, pour `refresh_series`, `rescan_series` (toutes les séries s'il est absent) et `series_search` (obligatoire). |
| `movie_id` | Identifiant Radarr du film, pour `refresh_movie`, `rescan_movie` (tous les films s'il est absent) et `movies_search` (obligatoire). |

```yaml
action: haarr.run_command
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  command: series_search
  series_id: 12
response_variable: commande   # facultatif : {id, name, status}
```

## `haarr.test_indexers` (Prowlarr)

Teste tous les indexeurs, relit les indexeurs en échec et renvoie le résultat.

```yaml
action: haarr.test_indexers
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
response_variable: test   # facultatif : {tested, failed: [{name, errors}]}
```

## `haarr.add_indexer` (Prowlarr, administrateurs seulement)

Ajoute un indexeur public à Prowlarr depuis sa définition, avec ses réglages par
défaut : activé, première adresse du site et premier profil de synchronisation.
Prowlarr teste l'indexeur avant de l'enregistrer : si le site ne répond pas, rien
n'est ajouté et l'action échoue avec le message de Prowlarr. `name` est le nom de
définition (`definition_name` dans la liste des non ajoutés) ou le nom. Les
indexeurs privés et semi-privés sont refusés : ils demandent votre compte,
ajoutez-les dans Prowlarr. Les listes sont relues ensuite.

```yaml
action: haarr.add_indexer
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  name: examplepublic
response_variable: ajout   # facultatif : {id, name}
```
