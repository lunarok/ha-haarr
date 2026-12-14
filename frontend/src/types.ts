// Minimal types of the Home Assistant frontend objects used by the card.

export interface HassEntity {
  entity_id: string;
  state: string;
  last_updated: string;
  attributes: Record<string, unknown>;
}

export interface HomeAssistant {
  states: Record<string, HassEntity>;
  locale?: { language: string };
  language?: string;
  user?: { is_admin: boolean };
  callWS<T>(msg: Record<string, unknown>): Promise<T>;
  callService(
    domain: string,
    service: string,
    data?: Record<string, unknown>,
  ): Promise<unknown>;
}

export type SectionId =
  | "indexers"
  | "unadded"
  | "upcoming"
  | "queue"
  | "wanted"
  | "health";

export interface HaarrCardConfig {
  type: string;
  entry?: string;
  entries?: string[];
  title?: string;
  sections?: SectionId[];
  max_items?: number;
  show_posters?: boolean;
}

export interface EntrySummary {
  entry_id: string;
  title: string;
  app_type: string;
  loaded: boolean;
}

export interface HealthItem {
  source: string | null;
  type: string | null;
  message: string | null;
  wiki_url: string | null;
}

export interface UnaddedIndexer {
  name: string;
  definition_name?: string;
  url: string;
  language: string;
  protocol: string;
  privacy: string;
}

export interface FailingIndexer {
  name: string;
  disabled_till: string | null;
  most_recent_failure: string | null;
  initial_failure: string | null;
}

export interface ProwlarrData {
  unadded: UnaddedIndexer[] | null;
  active: number | null;
  total: number | null;
  failing: FailingIndexer[] | null;
}

export interface UpcomingSeries {
  series: string;
  next_episode: string;
  title: string;
  date: string | null;
  air_date: string | null;
  episodes: number;
  poster: string | null;
}

export interface QueueItem {
  series: string | null;
  episode: string;
  title: string | null;
  progress: number;
  time_left: string | null;
  estimated_completion: string | null;
  status: string | null;
}

export interface WantedSeries {
  series: string;
  missing: number;
  episodes: string[];
}

export interface DiskSpace {
  path: string;
  free: number | null;
  total: number | null;
  free_percent: number | null;
}

export interface SonarrData {
  upcoming: UpcomingSeries[] | null;
  upcoming_episodes: number | null;
  wanted_total: number | null;
  wanted: WantedSeries[] | null;
  queue_total: number | null;
  queue: QueueItem[] | null;
  series_count: number | null;
  disk_space: DiskSpace[] | null;
}

export interface UpcomingMovie {
  title: string;
  year: number | null;
  release_type: string;
  date: string;
  poster?: string | null;
}

export interface MovieQueueItem {
  movie: string | null;
  year: number | null;
  title: string | null;
  progress: number;
  time_left: string | null;
  estimated_completion: string | null;
  status: string | null;
}

export interface MissingMovie {
  title: string;
  year: number | null;
}

export interface RadarrData {
  upcoming: UpcomingMovie[] | null;
  upcoming_releases: number | null;
  wanted_total: number | null;
  wanted: MissingMovie[] | null;
  queue_total: number | null;
  queue: MovieQueueItem[] | null;
  movies_count: number | null;
  disk_space: DiskSpace[] | null;
}

export interface CardData {
  entry_id: string;
  title: string;
  app_type: string;
  url: string;
  version: string | null;
  available: boolean;
  health: HealthItem[];
  entities: Record<string, string>;
  prowlarr?: ProwlarrData;
  sonarr?: SonarrData;
  radarr?: RadarrData;
}
