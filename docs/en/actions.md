# Actions

🇫🇷 [Version française](../fr/actions.md)

The `get_*` actions return data, and the others can return their result: use
`response_variable`. `config_entry_id` is the entry of the application: pick it in
the action editor.

## `haarr.get_unadded_indexers` (Prowlarr)

Reads Prowlarr now and returns the public indexers not added yet. Fields left out
use the options of the entry.

| Field | Description |
|---|---|
| `config_entry_id` | The Prowlarr entry. |
| `languages` | Language codes, for example `["fr", "en"]`; `[]` for every language. |
| `exclude_adult` | Leave out the adult indexers. |
| `include_semi_private` | Also list the semi-private indexers. |

```yaml
action: haarr.get_unadded_indexers
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  languages: [fr]
response_variable: result
# result: {count: 2, indexers: [{name, definition_name, url, language, protocol, privacy}, ...]}
```

Notify when a new public indexer shows up:

```yaml
triggers:
  - trigger: state
    entity_id: sensor.prowlarr_public_indexers_not_added
conditions:
  - "{{ trigger.to_state.state | int(0) > trigger.from_state.state | int(0) }}"
actions:
  - action: notify.notify
    data:
      message: >-
        {{ trigger.to_state.state }} public indexers not added:
        {{ state_attr(trigger.entity_id, 'indexers') | map(attribute='name') | join(', ') }}
```

## `haarr.get_upcoming` (Sonarr, Radarr)

Reads the Sonarr calendar from now, or the Radarr calendar from today, over a
number of days.

| Field | Description |
|---|---|
| `config_entry_id` | The Sonarr or Radarr entry. |
| `days` | Days to read (1 to 730). Default: the horizon of the options (183). |

```yaml
action: haarr.get_upcoming
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  days: 7
response_variable: upcoming
# upcoming: {count, series: [{series, next_episode, title, date, episodes}],
#            episodes: [{series, episode, title, air_date, has_file}]}
# with Radarr: {count, movies: [{title, year, release_type, date}],
#               releases: [{title, year, release_type, date, has_file}]}
```

## `haarr.run_command`

Starts a task in the application. Only the commands of this list are accepted; any
other is refused.

| Application | Commands |
|---|---|
| Prowlarr | `application_indexer_sync`, `backup`, `check_health` |
| Sonarr | `backup`, `check_health`, `missing_episode_search`, `refresh_series`, `rescan_series`, `rss_sync`, `series_search` |
| Radarr | `backup`, `check_health`, `missing_movies_search`, `movies_search`, `refresh_movie`, `rescan_movie`, `rss_sync` |

| Field | Description |
|---|---|
| `config_entry_id` | The HAarr entry. |
| `command` | The command. |
| `series_id` | Sonarr series id, for `refresh_series`, `rescan_series` (all series when left out) and `series_search` (required). |
| `movie_id` | Radarr movie id, for `refresh_movie`, `rescan_movie` (all movies when left out) and `movies_search` (required). |

```yaml
action: haarr.run_command
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  command: series_search
  series_id: 12
response_variable: command   # optional: {id, name, status}
```

## `haarr.test_indexers` (Prowlarr)

Tests every indexer, refreshes the failing indexers and returns the result.

```yaml
action: haarr.test_indexers
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
response_variable: test   # optional: {tested, failed: [{name, errors}]}
```

## `haarr.add_indexer` (Prowlarr, admin users only)

Adds a public indexer to Prowlarr from its definition, with its default settings:
enabled, the first site address and the first sync profile. Prowlarr tests the
indexer before saving it: if the site does not answer, nothing is added and the
action fails with Prowlarr's message. `name` is the definition name
(`definition_name` in the unadded list) or the name. Private and semi-private
indexers are refused: they need your account, add them in Prowlarr. The lists are
read again afterwards.

```yaml
action: haarr.add_indexer
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  name: examplepublic
response_variable: added   # optional: {id, name}
```
