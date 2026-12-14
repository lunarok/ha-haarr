# La carte HAarr

🇬🇧 [English version](../en/card.md)

HAarr est livrée avec sa carte Lovelace : un onglet par application (Prowlarr,
Sonarr, Radarr), avec les listes complètes lues directement dans l'intégration.

Il n'y a **rien à installer** : l'intégration sert la carte et la charge dans tous
les tableaux de bord. Après une mise à jour de HAarr, rechargez la page une fois
(l'adresse de la carte change à chaque version, le navigateur ne peut donc pas
garder une ancienne copie).

## Ajouter la carte

1. Ouvrez un tableau de bord, puis **Modifier le tableau de bord → Ajouter une carte**.
2. Cherchez **HAarr** et choisissez-la.
3. Choisissez les applications (un onglet chacune, dans l'ordre de la liste), puis
   enregistrez.

Ou en YAML :

```yaml
type: custom:haarr-card
entries:
  - 0123456789abcdef0123456789abcdef   # Prowlarr
  - fedcba9876543210fedcba9876543210   # Sonarr
  - 00112233445566778899aabbccddeeff   # Radarr
```

L'éditeur visuel remplit les identifiants pour vous. Pour en trouver un à la main :
**Paramètres → Appareils et services → HAarr**, ouvrez l'application ; l'identifiant
est à la fin de l'adresse (`…#config_entry=<id>`).

## Options

| Option | Par défaut | Description |
|---|---|---|
| `entries` | | Entrées affichées, un onglet chacune, dans cet ordre. |
| `entry` | | Raccourci pour une seule application (pas de barre d'onglets). |
| `title` | aucun | Titre au-dessus des onglets. |
| `sections` | toutes | Sections affichées, dans cet ordre : `indexers`, `unadded`, `upcoming`, `queue`, `wanted`, `health`. Chaque onglet garde celles de son application. |
| `max_items` | `10` | Lignes affichées par liste avant « Afficher plus ». |
| `show_posters` | `true` | Afficher les affiches des séries et des films (Sonarr, Radarr). |

## Contenu des onglets

**Prowlarr**

- `indexers` : indexeurs actifs, en échec et santé en pastilles (un appui ouvre leur
  historique), puis les indexeurs en échec et jusqu'à quand ils sont désactivés.
- `unadded` : indexeurs publics non ajoutés, avec langue, protocole et lien du site.
  Les administrateurs ont aussi un bouton **Ajouter** sur chaque ligne : il demande
  une confirmation, appelle `haarr.add_indexer` et affiche si Prowlarr l'a accepté.
- Boutons : **Tester tous**, **Relire**.

**Sonarr**

- `upcoming` : une ligne par série avec son affiche, le prochain épisode, la date
  relative et le nombre d'épisodes annoncés, triées par date.
- `queue` : téléchargements avec barre d'avancement, temps restant et état.
- `wanted` : épisodes manquants groupés par série (premiers épisodes), avec un
  bouton **Rechercher**.
- Boutons : **Synchro RSS**, **Relire**.

**Radarr**

- `upcoming` : une ligne par film avec son affiche, la prochaine sortie (cinéma,
  numérique ou physique) et la date relative.
- `queue` : téléchargements avec barre d'avancement, temps restant et état.
- `wanted` : films manquants, avec un bouton **Rechercher**.
- Boutons : **Synchro RSS**, **Relire**.

**Toutes** : `health` liste les problèmes signalés par l'application (avec un lien
vers son aide) et, pour Sonarr et Radarr, l'espace libre de chaque dossier racine.

## Remarques

- Les listes viennent de la commande websocket `haarr/card_data`, pas des attributs
  d'état : elles sont complètes même quand l'option `max_items` de l'intégration
  coupe les attributs. La carte les relit quand une entité de l'application change,
  et toutes les 5 minutes.
- Les affiches sont chargées par votre navigateur depuis l'adresse publique connue
  de Sonarr ou Radarr (images TheTVDB ou TMDB) : sans accès Internet, elles sont masquées.
- Une section ou un bouton disparaît si son entité est désactivée.

## Exemples

Seulement Sonarr, à venir et téléchargements, sans affiches :

```yaml
type: custom:haarr-card
entry: fedcba9876543210fedcba9876543210
sections: [upcoming, queue]
show_posters: false
max_items: 5
```
