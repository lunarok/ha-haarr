# Actions

🇬🇧 [English version](../en/actions.md)

Les deux actions renvoient des données (utilisez `response_variable`).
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
# resultat : {count: 2, indexers: [{name, url, language, protocol, privacy}, ...]}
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

## `haarr.get_upcoming` (Sonarr)

Lit le calendrier Sonarr à partir de maintenant sur un nombre de jours.

| Champ | Description |
|---|---|
| `config_entry_id` | L'entrée Sonarr. |
| `days` | Jours à lire (1 à 730). Par défaut : l'horizon des options (183). |

```yaml
action: haarr.get_upcoming
data:
  config_entry_id: 0123456789abcdef0123456789abcdef
  days: 7
response_variable: a_venir
# a_venir : {count, series: [{series, next_episode, title, date, episodes}],
#            episodes: [{series, episode, title, air_date, has_file}]}
```
