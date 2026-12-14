# Installation

🇬🇧 [English version](../en/installation.md)

## Prérequis

- Home Assistant 2026.10 ou plus récent.
- [HACS](https://hacs.xyz/).
- Prowlarr 1.0 ou plus récent, Sonarr 4.0 ou plus récent et/ou Radarr 5.0 ou plus
  récent, joignables depuis Home Assistant.

## Avec HACS

1. Ouvrez HACS, menu **⋮ → Dépôts personnalisés**.
2. Ajoutez `https://github.com/lunarok/ha-haarr`, type **Intégration**.
3. Cherchez **HAarr**, installez-la, puis redémarrez Home Assistant.

## À la main

1. Téléchargez `haarr.zip` depuis la [dernière version](https://github.com/lunarok/ha-haarr/releases/latest).
2. Décompressez-le dans `config/custom_components/haarr/`.
3. Redémarrez Home Assistant.

## Ajouter une application

**Paramètres → Appareils et services → Ajouter une intégration → HAarr**, puis suivez
les étapes de la [configuration](configuration.md). Ajoutez l'intégration une fois par
application (une entrée pour Prowlarr, une pour Sonarr, une pour Radarr).

## Désinstaller

**Paramètres → Appareils et services → HAarr → ⋮ → Supprimer** sur chaque entrée, puis
désinstallez HAarr dans HACS. Les réparations d'une entrée sont supprimées avec elle.
