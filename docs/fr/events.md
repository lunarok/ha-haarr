# Événements

🇬🇧 [English version](../en/events.md)

HAarr déclenche ces événements sur le bus de Home Assistant quand quelque chose
change entre deux lectures. Rien n'est déclenché à la première lecture après un
redémarrage ou un rechargement. Chaque événement porte `config_entry_id` et
`application` (le titre de l'entrée).

| Événement | Quand | Données |
|---|---|---|
| `haarr_new_public_indexer` | Un indexeur public non ajouté apparaît (Prowlarr, une fois par jour par défaut). | `name`, `url`, `language`, `protocol`, `privacy` |
| `haarr_indexer_failed` | Un indexeur est désactivé après des échecs (Prowlarr). | `name`, `disabled_till`, `most_recent_failure`, `initial_failure` |
| `haarr_health_issue` | L'application signale un nouvel avertissement ou une nouvelle erreur (après les contrôles ignorés et le délai des échecs d'indexeur). | `source`, `type`, `message` |
| `haarr_download_completed` | Un élément quitte la file d'attente Sonarr et son épisode est importé. | `series`, `episode` (`S02E03`), `title` (épisode), `release` |
| `haarr_download_completed` | Un élément quitte la file d'attente Radarr et son film est importé. | `movie`, `year`, `release` |

L'événement de téléchargement n'est vérifié que si toute la file tient dans les
éléments lus (option *Éléments gardés dans les listes*, 100 par défaut).

## Exemple

```yaml
triggers:
  - trigger: event
    event_type: haarr_download_completed
actions:
  - action: notify.notify
    data:
      message: "{{ trigger.event.data.series }} {{ trigger.event.data.episode }} est prêt"
```
