# Entités

🇬🇧 [English version](../en/entities.md)

Chaque application est un appareil. Les identifiants d'entités suivent le nom de
l'appareil et le nom de l'entité dans la langue de Home Assistant, par exemple
`sensor.prowlarr_indexeurs_publics_non_ajoutes` en français ou
`sensor.prowlarr_public_indexers_not_added` en anglais. Les exemples ci-dessous
utilisent les identifiants français.

## Toutes les applications

| Entité | Type | État et attributs |
|---|---|---|
| Santé | `binary_sensor` (problème) | Actif quand l'application signale un avertissement ou une erreur, sauf les [contrôles ignorés et les échecs d'indexeur récents](configuration.md#toutes-les-applications). Attribut `messages` : `source`, `type`, `message`, `wiki_url`. Une réparation est créée par avertissement ou erreur, avec son lien d'aide, et supprimée une fois le problème résolu. |
| Version | `sensor` (diagnostic) | Version de l'application. |
| Relire | `button` | Relit tout tout de suite. |

## Prowlarr

| Entité | Type | État et attributs |
|---|---|---|
| Indexeurs publics non ajoutés | `sensor` | Nombre de définitions retenues par les [filtres](configuration.md#prowlarr). Attribut `indexers` : `name`, `definition_name`, `url` (première adresse du site), `language`, `protocol` (`torrent` ou `usenet`), `privacy`, trié par nom. |
| Indexeurs actifs | `sensor` | Nombre d'indexeurs activés. |
| Indexeurs en échec | `sensor` | Indexeurs désactivés après des échecs. Attribut `indexers` : `name`, `disabled_till`, `most_recent_failure`, `initial_failure`. |
| Tester tous les indexeurs | `button` | Lance le test de tous les indexeurs de Prowlarr, puis relit. |
| Applications synchronisées | `sensor` | Applications que Prowlarr tient à jour. Attribut `applications` : `name`, `implementation`, `sync_level` (`disabled`, `addOnly`, `fullSync`). |
| Requêtes, Récupérations, Requêtes en échec, Récupérations en échec | `sensor`, désactivés par défaut | Totaux de tous les indexeurs, d'après les statistiques de Prowlarr. Attribut `indexers` (sur Requêtes) : les mêmes nombres et le `average_response_time` de chaque indexeur. |
| Temps de réponse moyen | `sensor` (durée, ms), désactivé par défaut | Moyenne des indexeurs, pondérée par leurs requêtes. |
| Synchroniser les applications | `button` | Envoie les indexeurs aux applications synchronisées. |

Une définition compte comme « non ajoutée » quand elle est publique (ou semi-privée si
demandé), que son nom de définition et son nom diffèrent tous deux des indexeurs
ajoutés, que sa langue correspond, qu'elle a une adresse de site et, sauf désactivation,
qu'elle n'a aucune catégorie adulte.

## Sonarr

| Entité | Type | État et attributs |
|---|---|---|
| Séries à venir | `sensor` | Séries ayant au moins un épisode annoncé dans l'horizon. Attribut `series` : `series`, `next_episode` (`S02E03`), `title`, `date` (date locale, `AAAA-MM-JJ`), `episodes` (nombre annoncé), trié par date. |
| Épisodes à venir | `sensor` | Épisodes diffusés depuis le début de la journée sur la période (1 jour par défaut). |
| Épisodes recherchés | `sensor` | Épisodes surveillés manquants. Attribut `series` : `series`, `missing`, `episodes` (codes dans l'ordre de diffusion). |
| File d'attente | `sensor` | Éléments de la file de téléchargement. Attribut `items` : `series`, `episode`, `title`, `progress` (%), `time_left`, `estimated_completion`, `status`. |
| Séries | `sensor` | Séries de la bibliothèque. |
| Épisodes | `calendar` | Un événement par épisode surveillé, « Série S02E03 - Titre », de la durée d'un épisode de la série. |
| Rechercher les épisodes manquants | `button` | Lance la recherche Sonarr de tous les épisodes manquants. |
| Synchro RSS | `button` | Lit tout de suite les flux RSS des indexeurs. |
| Espace libre *dossier*, Espace libre *dossier* (%) | `sensor`, désactivés par défaut | Une paire par dossier racine : espace libre (en Go) et pourcentage libre du disque qui le contient. Créés pour les dossiers connus au chargement de l'entrée. |

## Radarr

| Entité | Type | État et attributs |
|---|---|---|
| Films à venir | `sensor` | Films ayant une sortie (cinéma, numérique ou physique) d'aujourd'hui à l'horizon. Attribut `movies` : `title`, `year`, `release_type` (`cinema`, `digital` ou `physical`), `date` (`AAAA-MM-JJ`) de la prochaine sortie, trié par date. |
| Sorties à venir | `sensor` | Sorties d'aujourd'hui sur la période (1 jour par défaut). |
| Films manquants | `sensor` | Films surveillés déjà sortis mais sans fichier. Attribut `movies` : `title`, `year`, trié par titre. |
| File d'attente | `sensor` | Éléments de la file de téléchargement. Attribut `items` : `movie`, `year`, `title` (release), `progress` (%), `time_left`, `estimated_completion`, `status`. |
| Films | `sensor` | Films de la bibliothèque. |
| Sorties | `calendar` | Un événement sur la journée par sortie d'un film surveillé, « Film (2026) - numérique ». |
| Rechercher les films manquants | `button` | Lance la recherche Radarr de tous les films manquants. |
| Synchro RSS | `button` | Lit tout de suite les flux RSS des indexeurs. |
| Espace libre *dossier*, Espace libre *dossier* (%) | `sensor`, désactivés par défaut | Comme pour Sonarr. |

Radarr enregistre les jours de sortie sans heure : ils sont affichés sur la journée.

Les attributs de liste ne sont pas enregistrés dans l'historique.

Voir aussi les [événements](events.md) déclenchés par HAarr.
