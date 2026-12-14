# HAarr

🇫🇷 [Lire en français](README.fr.md)

<img src="docs/brand/icon.svg" alt="HAarr icon" width="96" align="right">

Home Assistant custom integration for the *arr applications: **Prowlarr**,
**Sonarr** and **Radarr** today, built so that Lidarr and Readarr can be added later.

HAarr is not affiliated with, nor endorsed by, the Servarr projects.

## What it gives you

**Prowlarr**

- Public indexers not added yet (filtered by language, without adult categories),
  with their site link: ideal to spot a new indexer worth adding.
- Active indexers and indexers disabled after failures.
- Health of the application, with one Home Assistant repair per reported problem.
- Buttons: refresh, test all indexers, sync the applications.
- Synchronised applications, and query, grab and failure statistics (disabled by
  default).
- Actions `haarr.get_unadded_indexers` (filters per call), `haarr.test_indexers` and
  `haarr.add_indexer` (add a public indexer, also from the card).

**Sonarr**

- Upcoming series over 6 months: next episode, date and number of announced
  episodes for each series.
- Upcoming episodes, wanted (missing) episodes grouped by series, download queue
  with progress, number of series, calendar of the episodes.
- Health with repairs, buttons to search the missing episodes and sync RSS.
- Free space of each root folder (disabled by default).
- Action `haarr.get_upcoming`.

**Radarr**

- Upcoming movies over 6 months with their next release (in cinemas, digital or
  physical), upcoming releases, missing movies, download queue with progress,
  number of movies, calendar of the releases.
- Health with repairs, buttons to search the missing movies and sync RSS.
- Free space of each root folder (disabled by default).
- Action `haarr.get_upcoming`.

**All**: action `haarr.run_command` (allowed commands only) and events for new
public indexers, failing indexers, health issues and completed downloads.

**Lovelace card**

- A built-in card with one tab per application: indexers, public indexers not
  added, upcoming series and movies with posters, downloads, missing episodes and
  movies, health and free space. Nothing to install: search for **HAarr** in **Add card**.

Everything is configured from the UI, and every text is available in English and
French.

## Requirements

- Home Assistant 2026.10 or later.
- Prowlarr 1.0 or later, Sonarr 4.0 or later, Radarr 5.0 or later, and their API key.

## Installation (HACS)

1. In HACS, add `https://github.com/lunarok/ha-haarr` as a custom repository of type
   *Integration*.
2. Install **HAarr** and restart Home Assistant.
3. **Settings → Devices & services → Add integration → HAarr**, once per application.

## Documentation

- [Installation](docs/en/installation.md)
- [Configuration and options](docs/en/configuration.md)
- [Entities](docs/en/entities.md)
- [Actions](docs/en/actions.md)
- [Events](docs/en/events.md)
- [The HAarr card](docs/en/card.md)
- [Dashboard examples](docs/en/dashboards.md)
- [Troubleshooting and FAQ](docs/en/troubleshooting.md)

## Contributing

Every merged pull request is released. Bump the version in
`custom_components/haarr/manifest.json` and fill in the English and French release
notes in the pull request template. See [CLAUDE.md](CLAUDE.md) for the project rules.

## License

GPL-3.0, see [LICENSE](LICENSE).
