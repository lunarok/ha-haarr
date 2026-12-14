# Exemples de tableaux de bord

🇬🇧 [English version](../en/dashboards.md)

Le plus simple est [la carte HAarr](card.md), qui affiche tout en onglets. Si vous
préférez les cartes standard, ces cartes Markdown affichent les listes. Remplacez
les identifiants par les vôtres.

## Prowlarr : indexeurs publics non ajoutés

```yaml
type: tile
entity: sensor.prowlarr_indexeurs_publics_non_ajoutes
tap_action:
  action: perform-action
  perform_action: button.press
  target:
    entity_id: button.prowlarr_relire
```

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.prowlarr_indexeurs_publics_non_ajoutes', 'indexers') or [] %}
  {% if not l %}Aucun indexeur public en attente.{% else %}
  | Indexeur | Langue | Site |
  |:---|:---|:---|
  {% for i in l %}| {{ i.name }} | {{ i.language }} | [{{ i.url | regex_replace('^https?://', '') | regex_replace('/$', '') }}]({{ i.url }}) |
  {% endfor %}{% endif %}
```

## Sonarr : séries à venir

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.sonarr_series_a_venir', 'series') or [] %}
  {% if not l %}Aucun épisode annoncé.{% else %}
  | Série | Prochain | Date | Annoncés |
  |---|---|---|---|
  {% for s in l %}| {{ s.series }} | {{ s.next_episode }} | {{ as_datetime(s.date).strftime('%d/%m/%Y') }} | {{ s.episodes }} |
  {% endfor %}{% endif %}
```

## Sonarr : épisodes recherchés

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.sonarr_episodes_recherches', 'series') or [] %}
  {% if not l %}Aucun épisode manquant.{% else %}
  | Série | Manquants | Épisodes |
  |---|---|---|
  {% for s in l %}| {{ s.series }} | {{ s.missing }} | {{ s.episodes[:3] | join(', ') }}{{ '…' if s.missing > 3 else '' }} |
  {% endfor %}{% endif %}
```

## Sonarr : file d'attente

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.sonarr_file_d_attente', 'items') or [] %}
  {% if not l %}Rien en cours de téléchargement.{% else %}
  {% for i in l %}- **{{ i.series }} {{ i.episode }}** : {{ i.progress }} %{{ ', reste ' ~ i.time_left if i.time_left else '' }}
  {% endfor %}{% endif %}
```

## Sonarr : calendrier

```yaml
type: calendar
entities:
  - calendar.sonarr_episodes
initial_view: listWeek
```

## Radarr : films à venir

```yaml
type: markdown
content: >-
  {% set types = {'cinema': 'au cinéma', 'digital': 'numérique', 'physical': 'physique'} %}
  {% set l = state_attr('sensor.radarr_films_a_venir', 'movies') or [] %}
  {% if not l %}Aucune sortie annoncée.{% else %}
  {% for m in l %}- **{{ m.title }}**{{ ' (' ~ m.year ~ ')' if m.year else '' }} : {{ types.get(m.release_type, m.release_type) }}, {{ m.date }}
  {% endfor %}{% endif %}
```

## Radarr : films manquants

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.radarr_films_manquants', 'movies') or [] %}
  {% if not l %}Aucun film manquant.{% else %}
  {% for m in l %}- {{ m.title }}{{ ' (' ~ m.year ~ ')' if m.year else '' }}
  {% endfor %}{% endif %}
```

## Radarr : calendrier

```yaml
type: calendar
entities:
  - calendar.radarr_sorties
initial_view: listWeek
```
