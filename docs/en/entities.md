# Entities

🇫🇷 [Version française](../fr/entities.md)

Each application is a device. Entity ids follow the device name and the entity name
in the language of Home Assistant, for example `sensor.prowlarr_public_indexers_not_added`
in English or `sensor.prowlarr_indexeurs_publics_non_ajoutes` in French. The
examples below use the English ids.

## Every application

| Entity | Type | State and attributes |
|---|---|---|
| Health | `binary_sensor` (problem) | On when the application reports a warning or an error, except the [ignored checks and recent indexer failures](configuration.md#every-application). Attribute `messages`: `source`, `type`, `message`, `wiki_url`. One repair is raised per warning or error, with its help link, and deleted once solved. |
| Version | `sensor` (diagnostic) | Version of the application. |
| Refresh | `button` | Reads everything now. |

## Prowlarr

| Entity | Type | State and attributes |
|---|---|---|
| Public indexers not added | `sensor` | Number of definitions kept by the [filters](configuration.md#prowlarr). Attribute `indexers`: `name`, `definition_name`, `url` (first site address), `language`, `protocol` (`torrent` or `usenet`), `privacy`, sorted by name. |
| Active indexers | `sensor` | Number of enabled indexers. |
| Failing indexers | `sensor` | Indexers disabled after failures. Attribute `indexers`: `name`, `disabled_till`, `most_recent_failure`, `initial_failure`. |
| Test all indexers | `button` | Runs Prowlarr's test of every indexer, then refreshes. |
| Synchronised applications | `sensor` | Applications Prowlarr keeps in sync. Attribute `applications`: `name`, `implementation`, `sync_level` (`disabled`, `addOnly`, `fullSync`). |
| Queries, Grabs, Failed queries, Failed grabs | `sensor`, disabled by default | Totals of every indexer, from Prowlarr's statistics. Attribute `indexers` (on Queries): the same counts and the `average_response_time` of each indexer. |
| Average response time | `sensor` (duration, ms), disabled by default | Average of the indexers, weighted by their queries. |
| Sync applications | `button` | Pushes the indexers to the synchronised applications. |

A definition counts as "not added" when it is public (or semi-private if asked), its
definition name and its name both differ from the added indexers, its language
matches, it has a site address and, unless disabled, it has no adult category.

## Sonarr

| Entity | Type | State and attributes |
|---|---|---|
| Upcoming series | `sensor` | Series with at least one episode announced within the horizon. Attribute `series`: `series`, `next_episode` (`S02E03`), `title`, `date` (local date, `YYYY-MM-DD`), `episodes` (announced count), sorted by date. |
| Upcoming episodes | `sensor` | Episodes airing from the start of today over the period (1 day by default). |
| Wanted episodes | `sensor` | Missing monitored episodes. Attribute `series`: `series`, `missing`, `episodes` (codes in air order). |
| Queue | `sensor` | Items in the download queue. Attribute `items`: `series`, `episode`, `title`, `progress` (%), `time_left`, `estimated_completion`, `status`. |
| Series | `sensor` | Series in the library. |
| Episodes | `calendar` | One event per monitored episode, "Series S02E03 - Title", lasting the runtime of the series. |
| Search missing episodes | `button` | Starts Sonarr's search of every missing episode. |
| RSS sync | `button` | Reads the RSS feeds of the indexers now. |
| Free space *folder*, Free space *folder* (%) | `sensor`, disabled by default | One pair per root folder: free space (in GB) and free percentage of the disk that holds it. Created for the folders known when the entry loads. |

## Radarr

| Entity | Type | State and attributes |
|---|---|---|
| Upcoming movies | `sensor` | Movies with a release (in cinemas, digital or physical) from today to the horizon. Attribute `movies`: `title`, `year`, `release_type` (`cinema`, `digital` or `physical`), `date` (`YYYY-MM-DD`) of the next release, sorted by date. |
| Upcoming releases | `sensor` | Releases from today over the period (1 day by default). |
| Missing movies | `sensor` | Monitored movies already released but without a file. Attribute `movies`: `title`, `year`, sorted by title. |
| Queue | `sensor` | Items in the download queue. Attribute `items`: `movie`, `year`, `title` (release), `progress` (%), `time_left`, `estimated_completion`, `status`. |
| Movies | `sensor` | Movies in the library. |
| Releases | `calendar` | One all-day event per release of a monitored movie, "Movie (2026) - digital". |
| Search missing movies | `button` | Starts Radarr's search of every missing movie. |
| RSS sync | `button` | Reads the RSS feeds of the indexers now. |
| Free space *folder*, Free space *folder* (%) | `sensor`, disabled by default | As for Sonarr. |

Radarr stores release days without a time: they are shown as whole days.

List attributes are not stored in the recorder history. See also the
[events](events.md) fired by HAarr.
