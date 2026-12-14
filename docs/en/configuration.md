# Configuration and options

🇫🇷 [Version française](../fr/configuration.md)

## Adding an application

| Field | Description |
|---|---|
| Application | Prowlarr, Sonarr or Radarr. |
| URL | Address of the application with its port and URL base if any, for example `http://192.0.2.10:9696` (Prowlarr) `http://192.0.2.10:8989` (Sonarr) or `http://192.0.2.10:7878` (Radarr). |
| API key | In the application: **Settings → General → Security → API Key**. |
| Verify the SSL certificate | Turn it off only for a self-signed certificate. |

HAarr reads `/system/status` to check the address before saving. Possible errors:

- **Cannot reach the application**: wrong address or port, or the application is down.
- **The API key was refused**: copy the key again from the application.
- **The address does not answer as the chosen application**: wrong application type,
  port or URL base (for example a Sonarr address chosen as Prowlarr).
- **This version is too old**: Prowlarr 1.0, Sonarr 4.0 and Radarr 5.0 are the minimum.

One entry is created per application; its name is the instance name set in the
application.

## Changing the address or the key

- **Reconfigure** (entry menu **⋮ → Reconfigure**): change the URL, the API key
  (leave it empty to keep the current one) or the certificate check.
- **Re-authentication**: when the application refuses the key, Home Assistant shows
  a notification asking for the new key.

## Options

Entry menu **Configure**. Saving reloads the entry.

### Every application

| Option | Default | Description |
|---|---|---|
| Status and health refresh | 15 min | Version, health checks and, for Prowlarr, the active and failing indexers; for Sonarr and Radarr, the wanted episodes or missing movies, the queue, the library and the free space. |
| Indexer failure delay | 3 days | The applications report an indexer as failing after a few hours. HAarr turns the health sensor on and raises a repair only once an indexer has kept failing for this many days (0: at once). |
| Ignored health checks | `AllowedHostsCheck` | Health checks (by source name) that never turn the health sensor on nor raise a repair. They stay listed in the `messages` attribute. |

### Prowlarr

| Option | Default | Description |
|---|---|---|
| Unadded indexers refresh | 24 h | The list of every indexer definition is large: once a day is enough. The **Refresh** button reads it now. |
| Languages | `fr`, `en` | Keep the definitions whose language starts with one of these codes (`fr` matches `fr-FR`). Empty: every language. |
| Exclude adult indexers | on | Leave out the definitions with a category between 6000 and 6999. |
| Include semi-private indexers | off | Also list the semi-private definitions. |

### Sonarr and Radarr

| Option | Default | Description |
|---|---|---|
| Calendar refresh | 60 min | Upcoming series and episodes, or movies and releases. |
| Upcoming horizon | 183 days | About 6 months. |
| Upcoming episodes or releases period | 1 day | Days counted by the **Upcoming episodes** (Sonarr) or **Upcoming releases** (Radarr) sensor, from today. |
| Items kept in the lists | 100 | Most items in each list attribute (upcoming, wanted or missing, queue). |
