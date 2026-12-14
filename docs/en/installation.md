# Installation

🇫🇷 [Version française](../fr/installation.md)

## Requirements

- Home Assistant 2026.10 or later.
- [HACS](https://hacs.xyz/).
- Prowlarr 1.0 or later, Sonarr 4.0 or later and/or Radarr 5.0 or later, reachable
  from Home Assistant.

## With HACS

1. Open HACS, menu **⋮ → Custom repositories**.
2. Add `https://github.com/lunarok/ha-haarr`, type **Integration**.
3. Search for **HAarr**, install it, then restart Home Assistant.

## Manually

1. Download `haarr.zip` from the [latest release](https://github.com/lunarok/ha-haarr/releases/latest).
2. Unzip it into `config/custom_components/haarr/`.
3. Restart Home Assistant.

## Add an application

**Settings → Devices & services → Add integration → HAarr**, then follow the
[configuration](configuration.md) steps. Add the integration once per application
(one entry for Prowlarr, one for Sonarr, one for Radarr).

## Remove

**Settings → Devices & services → HAarr → ⋮ → Delete** on each entry, then uninstall
HAarr from HACS. The repairs raised by an entry are deleted with it.
