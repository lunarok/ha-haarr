import type { CardData } from "../src/types";

export const PROWLARR: CardData = {
  entry_id: "p1",
  title: "Prowlarr",
  app_type: "prowlarr",
  url: "http://192.0.2.10:9696",
  version: "2.0.0",
  available: true,
  health: [],
  entities: {
    "sensor.active_indexers": "sensor.prowlarr_active_indexers",
    "sensor.failing_indexers": "sensor.prowlarr_failing_indexers",
    "binary_sensor.health": "binary_sensor.prowlarr_health",
    "button.refresh": "button.prowlarr_refresh",
    "button.test_all_indexers": "button.prowlarr_test_all_indexers",
  },
  prowlarr: {
    active: 4,
    total: 5,
    failing: [
      {
        name: "Broken Indexer",
        disabled_till: "2026-12-14T15:00:00Z",
        most_recent_failure: "2026-12-14T11:00:00Z",
        initial_failure: "2026-12-14T10:00:00Z",
      },
    ],
    unadded: Array.from({ length: 12 }, (_, i) => ({
      name: `Public ${String(i + 1).padStart(2, "0")}`,
      definition_name: `public${i + 1}`,
      url: `https://public${i + 1}.example.com/`,
      language: "en-US",
      protocol: "torrent",
      privacy: "public",
    })),
  },
};

export const SONARR: CardData = {
  entry_id: "s1",
  title: "Sonarr",
  app_type: "sonarr",
  url: "http://192.0.2.10:8989",
  version: "4.0.0",
  available: true,
  health: [
    {
      source: "IndexerCheck",
      type: "warning",
      message: "No indexer available",
      wiki_url: "https://wiki.example.com/indexers",
    },
  ],
  entities: {
    "sensor.upcoming_series": "sensor.sonarr_upcoming_series",
    "button.refresh": "button.sonarr_refresh",
    "button.search_missing": "button.sonarr_search_missing",
    "button.rss_sync": "button.sonarr_rss_sync",
  },
  sonarr: {
    upcoming: [
      {
        series: "Example Show",
        next_episode: "S02E03",
        title: "Third",
        date: "2026-12-16",
        air_date: "2026-12-16T02:00:00+00:00",
        episodes: 3,
        poster: "https://artworks.example.com/posters/1.jpg",
      },
      {
        series: "Another Series",
        next_episode: "S01E07",
        title: "",
        date: "2027-02-17",
        air_date: "2027-02-17T02:00:00+00:00",
        episodes: 1,
        poster: null,
      },
    ],
    upcoming_episodes: 2,
    wanted_total: 4,
    wanted: [
      { series: "Old Series", missing: 4, episodes: ["S03E01", "S03E02", "S03E03", "S03E04"] },
    ],
    queue_total: 1,
    queue: [
      {
        series: "Example Show",
        episode: "S02E02",
        title: "Example.Show.S02E02.1080p",
        progress: 42.5,
        time_left: "00:12:34",
        estimated_completion: null,
        status: "downloading",
      },
    ],
    series_count: 12,
    disk_space: [{ path: "/tv", free: 500e9, total: 2e12, free_percent: 25 }],
  },
};

export const RADARR: CardData = {
  entry_id: "r1",
  title: "Radarr",
  app_type: "radarr",
  url: "http://192.0.2.10:7878",
  version: "5.28.0",
  available: true,
  health: [],
  entities: {
    "button.refresh": "button.radarr_refresh",
    "button.search_missing": "button.radarr_search_missing",
    "button.rss_sync": "button.radarr_rss_sync",
  },
  radarr: {
    upcoming: [
      {
        title: "Example Movie",
        year: 2026,
        release_type: "digital",
        date: "2026-12-16",
        poster: "https://image.example.com/movie1.jpg",
      },
      { title: "Another Film", year: null, release_type: "cinema", date: "2027-01-20", poster: null },
    ],
    upcoming_releases: 1,
    wanted_total: 2,
    wanted: [
      { title: "Example Movie", year: 2026 },
      { title: "Zulu Classic", year: 1990 },
    ],
    queue_total: 1,
    queue: [
      {
        movie: "Example Movie",
        year: 2026,
        title: "Example.Movie.2026.1080p",
        progress: 60,
        time_left: "00:20:00",
        estimated_completion: "2026-12-16T12:20:00Z",
        status: "downloading",
      },
    ],
    movies_count: 5,
    disk_space: [{ path: "/movies", free: 500e9, total: 2e12, free_percent: 25 }],
  },
};
