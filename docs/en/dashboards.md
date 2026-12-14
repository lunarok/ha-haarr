# Dashboard examples

🇫🇷 [Version française](../fr/dashboards.md)

The simplest is [the HAarr card](card.md), which shows everything in tabs. If you
prefer standard cards, these Markdown cards show the lists. Replace the entity ids
with yours.

## Prowlarr: public indexers not added

```yaml
type: tile
entity: sensor.prowlarr_public_indexers_not_added
tap_action:
  action: perform-action
  perform_action: button.press
  target:
    entity_id: button.prowlarr_refresh
```

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.prowlarr_public_indexers_not_added', 'indexers') or [] %}
  {% if not l %}No public indexer waiting.{% else %}
  | Indexer | Language | Site |
  |:---|:---|:---|
  {% for i in l %}| {{ i.name }} | {{ i.language }} | [{{ i.url | regex_replace('^https?://', '') | regex_replace('/$', '') }}]({{ i.url }}) |
  {% endfor %}{% endif %}
```

## Sonarr: upcoming series

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.sonarr_upcoming_series', 'series') or [] %}
  {% if not l %}No episode announced.{% else %}
  | Series | Next | Date | Announced |
  |---|---|---|---|
  {% for s in l %}| {{ s.series }} | {{ s.next_episode }} | {{ as_datetime(s.date).strftime('%d/%m/%Y') }} | {{ s.episodes }} |
  {% endfor %}{% endif %}
```

## Sonarr: wanted episodes

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.sonarr_wanted_episodes', 'series') or [] %}
  {% if not l %}No missing episode.{% else %}
  | Series | Missing | Episodes |
  |---|---|---|
  {% for s in l %}| {{ s.series }} | {{ s.missing }} | {{ s.episodes[:3] | join(', ') }}{{ '…' if s.missing > 3 else '' }} |
  {% endfor %}{% endif %}
```

## Sonarr: queue

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.sonarr_queue', 'items') or [] %}
  {% if not l %}Nothing downloading.{% else %}
  {% for i in l %}- **{{ i.series }} {{ i.episode }}**: {{ i.progress }} %{{ ', ' ~ i.time_left ~ ' left' if i.time_left else '' }}
  {% endfor %}{% endif %}
```

## Sonarr: calendar

```yaml
type: calendar
entities:
  - calendar.sonarr_episodes
initial_view: listWeek
```

## Radarr: upcoming movies

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.radarr_upcoming_movies', 'movies') or [] %}
  {% if not l %}No release announced.{% else %}
  {% for m in l %}- **{{ m.title }}**{{ ' (' ~ m.year ~ ')' if m.year else '' }}: {{ m.release_type }}, {{ m.date }}
  {% endfor %}{% endif %}
```

## Radarr: missing movies

```yaml
type: markdown
content: >-
  {% set l = state_attr('sensor.radarr_missing_movies', 'movies') or [] %}
  {% if not l %}No missing movie.{% else %}
  {% for m in l %}- {{ m.title }}{{ ' (' ~ m.year ~ ')' if m.year else '' }}
  {% endfor %}{% endif %}
```

## Radarr: calendar

```yaml
type: calendar
entities:
  - calendar.radarr_releases
initial_view: listWeek
```
