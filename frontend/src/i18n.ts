// Texts of the card and its editor, in English and French.

const en = {
  no_entry: "Choose a HAarr application in the card options.",
  not_loaded: "{name} is not available. Check the integration.",
  error: "Could not read {name}: {error}",
  loading: "Loading…",
  unavailable: "The application does not answer: the lists may be out of date.",
  active: "Active",
  failing: "Failing",
  health: "Health",
  health_ok: "OK",
  health_problems: "{count} problem(s)",
  failing_title: "Failing indexers",
  failing_none: "No failing indexer.",
  disabled_till: "disabled {when}",
  unadded_title: "Public indexers not added",
  unadded_none: "No public indexer waiting.",
  col_indexer: "Indexer",
  col_language: "Language",
  col_protocol: "Protocol",
  col_site: "Site",
  test_all: "Test all",
  refresh: "Refresh",
  rss_sync: "RSS sync",
  search: "Search",
  upcoming_title: "Upcoming",
  upcoming_none: "No episode announced.",
  announced: "{count} announced",
  queue_title: "Downloading",
  queue_none: "Nothing downloading.",
  left: "{time} left",
  wanted_title: "Missing",
  wanted_none: "No missing episode.",
  missing: "{count} missing",
  health_title: "Health",
  health_none: "No problem reported.",
  disk_title: "Free space",
  disk_free: "{free} free",
  series_count: "{count} series",
  show_more: "Show {count} more",
  show_less: "Show less",
  more_info: "More info",
  today: "today",
  // Editor.
  ed_entries: "Applications (one tab each)",
  ed_title: "Title (optional)",
  ed_sections: "Sections, in order",
  ed_max_items: "Rows per list",
  ed_show_posters: "Show posters",
  sec_indexers: "Prowlarr: indexers",
  sec_unadded: "Prowlarr: public indexers not added",
  sec_upcoming: "Sonarr: upcoming",
  sec_queue: "Sonarr: downloading",
  sec_wanted: "Sonarr: missing",
  sec_health: "Health and free space",
};

export type I18nKey = keyof typeof en;

const fr: Record<I18nKey, string> = {
  no_entry: "Choisissez une application HAarr dans les options de la carte.",
  not_loaded: "{name} n'est pas disponible. Vérifiez l'intégration.",
  error: "Lecture de {name} impossible : {error}",
  loading: "Chargement…",
  unavailable:
    "L'application ne répond pas : les listes ne sont peut-être pas à jour.",
  active: "Actifs",
  failing: "En échec",
  health: "Santé",
  health_ok: "OK",
  health_problems: "{count} problème(s)",
  failing_title: "Indexeurs en échec",
  failing_none: "Aucun indexeur en échec.",
  disabled_till: "désactivé {when}",
  unadded_title: "Indexeurs publics non ajoutés",
  unadded_none: "Aucun indexeur public en attente.",
  col_indexer: "Indexeur",
  col_language: "Langue",
  col_protocol: "Protocole",
  col_site: "Site",
  test_all: "Tester tous",
  refresh: "Relire",
  rss_sync: "Synchro RSS",
  search: "Rechercher",
  upcoming_title: "À venir",
  upcoming_none: "Aucun épisode annoncé.",
  announced: "{count} annoncé(s)",
  queue_title: "En téléchargement",
  queue_none: "Aucun téléchargement en cours.",
  left: "reste {time}",
  wanted_title: "Manquants",
  wanted_none: "Aucun épisode manquant.",
  missing: "{count} manquant(s)",
  health_title: "Santé",
  health_none: "Aucun problème signalé.",
  disk_title: "Espace libre",
  disk_free: "{free} libres",
  series_count: "{count} séries",
  show_more: "Afficher {count} de plus",
  show_less: "Afficher moins",
  more_info: "En savoir plus",
  today: "aujourd'hui",
  ed_entries: "Applications (un onglet chacune)",
  ed_title: "Titre (facultatif)",
  ed_sections: "Sections, dans l'ordre",
  ed_max_items: "Lignes par liste",
  ed_show_posters: "Afficher les affiches",
  sec_indexers: "Prowlarr : indexeurs",
  sec_unadded: "Prowlarr : indexeurs publics non ajoutés",
  sec_upcoming: "Sonarr : à venir",
  sec_queue: "Sonarr : en téléchargement",
  sec_wanted: "Sonarr : manquants",
  sec_health: "Santé et espace libre",
};

export const TRANSLATIONS: Record<string, Record<I18nKey, string>> = { en, fr };

export function language(hass?: {
  locale?: { language: string };
  language?: string;
}): string {
  return hass?.locale?.language ?? hass?.language ?? "en";
}

export function localize(
  lang: string,
  key: I18nKey,
  values: Record<string, string | number> = {},
): string {
  const table = TRANSLATIONS[lang.split("-")[0]] ?? en;
  return table[key].replace(/\{(\w+)\}/g, (_, name: string) =>
    name in values ? String(values[name]) : `{${name}}`,
  );
}
