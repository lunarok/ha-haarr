# HAarr

🇫🇷 [Lire en français](README.fr.md)

Home Assistant custom integration for the *arr applications: **Prowlarr** and
**Sonarr** first, with Radarr, Lidarr and Readarr to follow.

> **Work in progress.** This repository currently holds the project skeleton and its
> CI. The first functional release will be 0.1.

HAarr is not affiliated with, nor endorsed by, the Servarr projects.

## Requirements

- Home Assistant 2026.10 or later.
- HACS.

## Installation (HACS)

1. In HACS, add `https://github.com/lunarok/ha-haarr` as a custom repository of type
   *Integration*.
2. Install **HAarr** and restart Home Assistant.

## Contributing

Every merged pull request is released. Bump the version in
`custom_components/haarr/manifest.json` and fill in the English and French release
notes in the pull request template. See [CLAUDE.md](CLAUDE.md) for the project rules.

## License

GPL-3.0, see [LICENSE](LICENSE).
