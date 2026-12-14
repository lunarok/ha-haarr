# The HAarr card

🇫🇷 [Version française](../fr/card.md)

HAarr comes with its own Lovelace card: one tab per application (Prowlarr, Sonarr,
Radarr), with the full lists read straight from the integration.

There is **nothing to install**: the integration serves the card and loads it on
every dashboard. After an update of HAarr, reload the page once (the address of the
card changes with each version, so the browser cannot keep an old copy).

## Add the card

1. Open a dashboard, then **Edit dashboard → Add card**.
2. Search for **HAarr** and pick it.
3. Choose the applications (one tab each, in the order of the list), then save.

Or in YAML:

```yaml
type: custom:haarr-card
entries:
  - 0123456789abcdef0123456789abcdef   # Prowlarr
  - fedcba9876543210fedcba9876543210   # Sonarr
  - 00112233445566778899aabbccddeeff   # Radarr
```

The visual editor fills in the entry ids for you. To find one by hand: **Settings →
Devices & services → HAarr**, open the application; the id is at the end of the
address (`…#config_entry=<id>`).

## Options

| Option | Default | Description |
|---|---|---|
| `entries` | | Config entries shown, one tab each, in this order. |
| `entry` | | Shortcut for a single application (no tab bar). |
| `title` | none | Title above the tabs. |
| `sections` | all | Sections shown, in this order: `indexers`, `unadded`, `upcoming`, `queue`, `wanted`, `health`. Each tab keeps the ones of its application. |
| `max_items` | `10` | Rows shown per list before "Show more". |
| `show_posters` | `true` | Show the series and movie posters (Sonarr, Radarr). |

## What each tab shows

**Prowlarr**

- `indexers`: active indexers, failing indexers and health as pills (tap one for its
  history), then the failing indexers and until when they are disabled.
- `unadded`: public indexers not added yet, with language, protocol and site link.
  Administrators also get an **Add** button on each row: it asks for confirmation,
  then calls `haarr.add_indexer` and shows whether Prowlarr accepted it.
- Buttons: **Test all**, **Refresh**.

**Sonarr**

- `upcoming`: one row per series with its poster, next episode, relative date and
  number of announced episodes, sorted by date.
- `queue`: downloads with a progress bar, time left and state.
- `wanted`: missing episodes grouped by series (first episodes), with a **Search**
  button.
- Buttons: **RSS sync**, **Refresh**.

**Radarr**

- `upcoming`: one row per movie with its poster, next release (in cinemas, digital
  or physical) and relative date.
- `queue`: downloads with a progress bar, time left and state.
- `wanted`: missing movies, with a **Search** button.
- Buttons: **RSS sync**, **Refresh**.

**All**: `health` lists the problems reported by the application (with a link to
its help) and, for Sonarr and Radarr, the free space of each root folder.

## Notes

- The lists come from the `haarr/card_data` websocket command, not from the state
  attributes, so they are complete even when `max_items` of the integration cuts
  the attributes. The card reads them again when an entity of the application
  changes, and every 5 minutes.
- Posters are loaded by your browser from the public address that Sonarr or Radarr
  knows (TheTVDB or TMDB artwork): without Internet access they are hidden.
- A section or a button disappears if its entity is disabled.

## Examples

Only Sonarr, upcoming and downloads, without posters:

```yaml
type: custom:haarr-card
entry: fedcba9876543210fedcba9876543210
sections: [upcoming, queue]
show_posters: false
max_items: 5
```
