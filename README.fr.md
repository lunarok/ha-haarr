# HAarr

🇬🇧 [Read in English](README.md)

Intégration personnalisée Home Assistant pour les applications *arr : **Prowlarr** et
**Sonarr** d'abord, puis Radarr, Lidarr et Readarr.

> **En cours de développement.** Ce dépôt contient pour l'instant le squelette du
> projet et sa CI. La première version fonctionnelle sera la 0.1.

HAarr n'est ni affilié aux projets Servarr, ni soutenu par eux.

## Prérequis

- Home Assistant 2026.10 ou plus récent.
- HACS.

## Installation (HACS)

1. Dans HACS, ajoutez `https://github.com/lunarok/ha-haarr` comme dépôt personnalisé de
   type *Intégration*.
2. Installez **HAarr** puis redémarrez Home Assistant.

## Contribuer

Chaque pull request fusionnée produit une release. Montez la version dans
`custom_components/haarr/manifest.json` et remplissez les notes de version en anglais
et en français du modèle de pull request. Les règles du projet sont dans
[CLAUDE.md](CLAUDE.md).

## Licence

GPL-3.0, voir [LICENSE](LICENSE).
