# Troubleshooting and FAQ

🇫🇷 [Version française](../fr/troubleshooting.md)

## The entities are unavailable

The application could not be read at the last refresh. The logs say why (timeout,
HTTP error). Check that the application runs and that Home Assistant can reach its
address. The entities come back at the next successful refresh.

## Home Assistant asks for a new API key

The application refused the key (it was regenerated). Open the notification and
enter the current key, from **Settings → General → Security** in the application.

## A repair says "health check"

The application itself reports a problem (an indexer down, a missing root folder,
an update...). Fix it in the application; the repair disappears at the next check.
The **Learn more** link opens the help page of the problem.

## The unadded indexers list looks wrong

- It is read once a day by default: press **Refresh**.
- Check the [options](configuration.md#prowlarr): languages, adult and semi-private
  indexers.
- An indexer added under another name is still recognised by its definition.

## Diagnostics

**Settings → Devices & services → HAarr → ⋮ → Download diagnostics**. The API key,
the URL and the local paths are removed; indexer settings are not included. Attach
the file to an [issue](https://github.com/lunarok/ha-haarr/issues).

## FAQ

**Do I still need the official Sonarr or Radarr integration?** No: HAarr covers
their upcoming, wanted or missing, queue and library sensors and the calendar. You
can run both side by side while you compare.

**Lidarr, Readarr?** Planned after Prowlarr, Sonarr and Radarr; the code is built
to add them.

**Is HAarr an official Servarr project?** No, it is not affiliated with the Servarr
projects.
