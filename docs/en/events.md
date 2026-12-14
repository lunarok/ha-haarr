# Events

🇫🇷 [Version française](../fr/events.md)

HAarr fires these events on the Home Assistant bus when something changes between
two refreshes. Nothing is fired on the first refresh after a restart or a reload.
Every event carries `config_entry_id` and `application` (the entry title).

| Event | When | Data |
|---|---|---|
| `haarr_new_public_indexer` | A public indexer not added yet appears (Prowlarr, daily by default). | `name`, `url`, `language`, `protocol`, `privacy` |
| `haarr_indexer_failed` | An indexer is disabled after failures (Prowlarr). | `name`, `disabled_till`, `most_recent_failure`, `initial_failure` |
| `haarr_health_issue` | The application reports a new warning or error (after the ignored checks and the indexer failure delay). | `source`, `type`, `message` |
| `haarr_download_completed` | An item leaves the Sonarr queue and its episode is imported. | `series`, `episode` (`S02E03`), `title` (episode), `release` |
| `haarr_download_completed` | An item leaves the Radarr queue and its movie is imported. | `movie`, `year`, `release` |

The download event is only checked when the whole queue fits in the items read
(option *Items kept in the lists*, 100 by default).

## Example

```yaml
triggers:
  - trigger: event
    event_type: haarr_download_completed
actions:
  - action: notify.notify
    data:
      message: "{{ trigger.event.data.series }} {{ trigger.event.data.episode }} is ready"
```
