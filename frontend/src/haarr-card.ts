// HAarr Lovelace card: one tab per *arr application (Prowlarr, Sonarr, Radarr).
//
// Loaded by the integration itself (no Lovelace resource to add). The lists
// come from the `haarr/card_data` websocket command, read again whenever one
// of the application's entities changes, and every few minutes.

import { LitElement, css, html, nothing, type TemplateResult } from "lit";
import {
  bytes,
  duration,
  fullDate,
  host,
  relativeDay,
  relativeTime,
} from "./format";
import { TRANSLATIONS, language, localize, type I18nKey } from "./i18n";
import type {
  CardData,
  HaarrCardConfig,
  HomeAssistant,
  ProwlarrData,
  SectionId,
  RadarrData,
  SonarrData,
  UnaddedIndexer,
} from "./types";
import "./editor";

export const CARD_VERSION = __HAARR_VERSION__;
const REFRESH_INTERVAL = 5 * 60_000;
const DEFAULT_MAX_ITEMS = 10;

export const APP_SECTIONS: Record<string, SectionId[]> = {
  prowlarr: ["indexers", "unadded", "health"],
  sonarr: ["upcoming", "queue", "wanted", "health"],
  radarr: ["upcoming", "queue", "wanted", "health"],
};
export const ALL_SECTIONS: SectionId[] = [
  "indexers",
  "unadded",
  "upcoming",
  "queue",
  "wanted",
  "health",
];
const APP_ICONS: Record<string, string> = {
  prowlarr: "mdi:magnify-scan",
  sonarr: "mdi:television-classic",
  radarr: "mdi:filmstrip",
};

/** `Title (2026)`, or the title alone when the year is unknown. */
export function movieLabel(movie: { title: string; year: number | null }): string {
  return movie.year ? `${movie.title} (${movie.year})` : movie.title;
}

/** Config entry ids of a card configuration (`entries`, or `entry`). */
export function configEntries(config: HaarrCardConfig): string[] {
  if (config.entries?.length) return config.entries;
  return config.entry ? [config.entry] : [];
}

interface TabState {
  data?: CardData;
  error?: string;
}

export class HaarrCard extends LitElement {
  static override properties = {
    hass: { attribute: false },
    _config: { state: true },
    _tabs: { state: true },
    _selected: { state: true },
    _expanded: { state: true },
    _busy: { state: true },
    _confirm: { state: true },
    _notices: { state: true },
  };

  hass?: HomeAssistant;
  _config?: HaarrCardConfig;
  _tabs: Record<string, TabState> = {};
  _selected = 0;
  _expanded = new Set<string>();
  _busy = new Set<string>();
  /** The unadded indexer waiting for confirmation (`entry:definition`). */
  _confirm?: string;
  /** The last add result of each entry. */
  _notices: Record<string, { ok: boolean; text: string }> = {};
  private _signature = "";
  private _timer?: number;
  private _fetching = new Set<string>();

  static getConfigElement(): HTMLElement {
    return document.createElement("haarr-card-editor");
  }

  static async getStubConfig(hass: HomeAssistant): Promise<Partial<HaarrCardConfig>> {
    try {
      const entries = await hass.callWS<{ entry_id: string }[]>({ type: "haarr/entries" });
      return { entries: entries.map((entry) => entry.entry_id) };
    } catch {
      return { entries: [] };
    }
  }

  setConfig(config: HaarrCardConfig): void {
    if (!config) throw new Error("Invalid configuration");
    if (config.sections?.some((section) => !ALL_SECTIONS.includes(section))) {
      throw new Error(`sections: use ${ALL_SECTIONS.join(", ")}`);
    }
    this._config = { ...config };
    this._tabs = {};
    this._signature = "";
    if (this._selected >= configEntries(this._config).length) this._selected = 0;
    if (this.hass) this._refreshIfNeeded(true);
  }

  getCardSize(): number {
    return 8;
  }

  getGridOptions(): Record<string, number> {
    return { columns: 12, min_columns: 6 };
  }

  override connectedCallback(): void {
    super.connectedCallback();
    this._timer = window.setInterval(() => this._refreshIfNeeded(true), REFRESH_INTERVAL);
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    window.clearInterval(this._timer);
  }

  protected override willUpdate(changed: Map<string, unknown>): void {
    if (changed.has("hass")) this._refreshIfNeeded(false);
  }

  private get _lang(): string {
    return language(this.hass);
  }

  private _t(key: I18nKey, values?: Record<string, string | number>): string {
    return localize(this._lang, key, values);
  }

  /** When the entities of the applications were last updated. */
  private _computeSignature(): string {
    if (!this.hass || !this._config) return "";
    const parts: string[] = [];
    for (const id of configEntries(this._config)) {
      const entities = this._tabs[id]?.data?.entities ?? {};
      for (const entityId of Object.values(entities)) {
        const state = this.hass.states[entityId];
        if (state) parts.push(`${entityId}:${state.last_updated}`);
      }
    }
    return parts.join("|");
  }

  /** Read the data again when an entity of the applications changed. */
  private _refreshIfNeeded(force: boolean): void {
    if (!this.hass || !this._config) return;
    const ids = configEntries(this._config);
    const signature = this._computeSignature();
    const missing = ids.some((id) => !this._tabs[id]);
    if (!force && !missing && signature === this._signature) return;
    this._signature = signature;
    for (const id of ids) this._fetch(id);
  }

  private async _fetch(entryId: string): Promise<void> {
    if (!this.hass || this._fetching.has(entryId)) return;
    this._fetching.add(entryId);
    try {
      const data = await this.hass.callWS<CardData>({
        type: "haarr/card_data",
        entry_id: entryId,
      });
      this._tabs = { ...this._tabs, [entryId]: { data } };
      this._signature = this._computeSignature();
    } catch (err) {
      const error = (err as { message?: string })?.message ?? String(err);
      this._tabs = { ...this._tabs, [entryId]: { ...this._tabs[entryId], error } };
    } finally {
      this._fetching.delete(entryId);
    }
  }

  private async _press(data: CardData, key: string): Promise<void> {
    const entityId = data.entities[`button.${key}`];
    if (!this.hass || !entityId) return;
    const busyKey = `${data.entry_id}:${key}`;
    this._busy = new Set([...this._busy, busyKey]);
    try {
      await this.hass.callService("button", "press", { entity_id: entityId });
      await this._fetch(data.entry_id);
    } finally {
      const busy = new Set(this._busy);
      busy.delete(busyKey);
      this._busy = busy;
    }
  }

  private async _addIndexer(data: CardData, item: UnaddedIndexer): Promise<void> {
    if (!this.hass) return;
    const name = item.definition_name || item.name;
    const busyKey = `${data.entry_id}:add:${name}`;
    this._confirm = undefined;
    this._busy = new Set([...this._busy, busyKey]);
    try {
      await this.hass.callService("haarr", "add_indexer", {
        config_entry_id: data.entry_id,
        name,
      });
      this._notices = {
        ...this._notices,
        [data.entry_id]: { ok: true, text: this._t("add_done", { name: item.name }) },
      };
      await this._fetch(data.entry_id);
    } catch (err) {
      const error = (err as { message?: string })?.message ?? String(err);
      this._notices = {
        ...this._notices,
        [data.entry_id]: {
          ok: false,
          text: this._t("add_failed", { name: item.name, error }),
        },
      };
    } finally {
      const busy = new Set(this._busy);
      busy.delete(busyKey);
      this._busy = busy;
    }
  }

  /** The add button of an unadded indexer, or its confirmation. */
  private _addCell(data: CardData, item: UnaddedIndexer): TemplateResult | typeof nothing {
    if (!this.hass?.user?.is_admin) return nothing;
    const name = item.definition_name || item.name;
    const key = `${data.entry_id}:${name}`;
    const busy = this._busy.has(`${data.entry_id}:add:${name}`);
    if (busy) {
      return html`<td class="add"><ha-icon icon="mdi:loading"></ha-icon></td>`;
    }
    if (this._confirm === key) {
      return html`<td class="add confirm">
        <span>${this._t("add_confirm", { name: item.name })}</span>
        <button class="link" @click=${() => this._addIndexer(data, item)}>
          ${this._t("add_yes")}
        </button>
        <button class="link muted" @click=${() => (this._confirm = undefined)}>
          ${this._t("add_no")}
        </button>
      </td>`;
    }
    return html`<td class="add">
      <button class="link" @click=${() => (this._confirm = key)}>${this._t("add")}</button>
    </td>`;
  }

  private _moreInfo(entityId: string | undefined): void {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent("hass-more-info", {
        detail: { entityId },
        bubbles: true,
        composed: true,
      }),
    );
  }

  private _sections(appType: string): SectionId[] {
    const allowed = APP_SECTIONS[appType] ?? ["health"];
    const wanted = this._config?.sections?.length ? this._config.sections : ALL_SECTIONS;
    return wanted.filter((section) => allowed.includes(section));
  }

  private get _maxItems(): number {
    const value = Number(this._config?.max_items ?? DEFAULT_MAX_ITEMS);
    return Number.isFinite(value) && value > 0 ? Math.floor(value) : DEFAULT_MAX_ITEMS;
  }

  /** The rows of a list shown now: `max_items` of them unless expanded. */
  private _shown<T>(id: string, items: T[]): T[] {
    return this._expanded.has(id) ? items : items.slice(0, this._maxItems);
  }

  /** The "show more" / "show less" toggle of a list. */
  private _toggle(id: string, total: number): TemplateResult | typeof nothing {
    const hidden = total - this._maxItems;
    if (hidden <= 0) return nothing;
    const expanded = this._expanded.has(id);
    const toggle = () => {
      const next = new Set(this._expanded);
      if (expanded) next.delete(id);
      else next.add(id);
      this._expanded = next;
    };
    return html`<button class="link more" @click=${toggle}>
      ${expanded ? this._t("show_less") : this._t("show_more", { count: hidden })}
    </button>`;
  }

  /** Cut a list to `max_items`, with a "show more" toggle. */
  private _limited<T>(
    id: string,
    items: T[],
    row: (item: T) => TemplateResult,
  ): TemplateResult {
    return html`${this._shown(id, items).map(row)}${this._toggle(id, items.length)}`;
  }

  private _action(
    data: CardData,
    key: string,
    label: I18nKey,
    icon: string,
  ): TemplateResult | typeof nothing {
    if (!data.entities[`button.${key}`]) return nothing;
    const busy = this._busy.has(`${data.entry_id}:${key}`);
    return html`<button
      class="action"
      ?disabled=${busy}
      @click=${() => this._press(data, key)}
    >
      <ha-icon .icon=${busy ? "mdi:loading" : icon}></ha-icon>${this._t(label)}
    </button>`;
  }

  private _empty(key: I18nKey): TemplateResult {
    return html`<div class="empty">${this._t(key)}</div>`;
  }

  // ---- Prowlarr ------------------------------------------------------------

  private _prowlarrIndexers(data: CardData, prowlarr: ProwlarrData): TemplateResult {
    const failing = prowlarr.failing ?? [];
    const problems = data.health.length;
    const pill = (
      label: I18nKey,
      value: string,
      tone: string,
      entityKey: string,
    ) => html`<button
      class="pill ${tone}"
      @click=${() => this._moreInfo(data.entities[entityKey])}
    >
      <span class="value">${value}</span><span class="label">${this._t(label)}</span>
    </button>`;
    return html`<section>
      <div class="pills">
        ${pill(
          "active",
          prowlarr.active === null ? "–" : `${prowlarr.active}/${prowlarr.total}`,
          "ok",
          "sensor.active_indexers",
        )}
        ${pill(
          "failing",
          prowlarr.failing === null ? "–" : String(failing.length),
          failing.length ? "warn" : "ok",
          "sensor.failing_indexers",
        )}
        ${pill(
          "health",
          problems ? this._t("health_problems", { count: problems }) : this._t("health_ok"),
          problems ? "error" : "ok",
          "binary_sensor.health",
        )}
      </div>
      ${failing.length
        ? html`<h3>${this._t("failing_title")}</h3>
            ${this._limited(
              `${data.entry_id}:failing`,
              failing,
              (item) => html`<div class="row">
                <ha-icon class="warn" icon="mdi:alert-circle-outline"></ha-icon>
                <div class="main"><div class="name">${item.name}</div></div>
                <div class="side" title=${fullDate(this._lang, item.disabled_till)}>
                  ${this._t("disabled_till", {
                    when: relativeTime(this._lang, item.disabled_till),
                  })}
                </div>
              </div>`,
            )}`
        : nothing}
    </section>`;
  }

  private _prowlarrUnadded(data: CardData, prowlarr: ProwlarrData): TemplateResult {
    const items = prowlarr.unadded ?? [];
    const notice = this._notices[data.entry_id];
    return html`<section>
      <h3>
        ${this._t("unadded_title")}
        ${prowlarr.unadded ? html`<span class="count">${items.length}</span>` : nothing}
      </h3>
      ${notice
        ? html`<div class="notice ${notice.ok ? "ok" : "warn"}">${notice.text}</div>`
        : nothing}
      ${items.length
        ? html`<table>
            <thead>
              <tr>
                <th>${this._t("col_indexer")}</th>
                <th>${this._t("col_language")}</th>
                <th class="narrow">${this._t("col_protocol")}</th>
                <th>${this._t("col_site")}</th>
                ${this.hass?.user?.is_admin ? html`<th></th>` : nothing}
              </tr>
            </thead>
            <tbody>
              ${this._shown(`${data.entry_id}:unadded`, items).map(
                (item) => html`<tr>
                  <td>${item.name}</td>
                  <td>${item.language}</td>
                  <td class="narrow">${item.protocol}</td>
                  <td>
                    <a href=${item.url} target="_blank" rel="noreferrer">${host(item.url)}</a>
                  </td>
                  ${this._addCell(data, item)}
                </tr>`,
              )}
            </tbody>
          </table>
          ${this._toggle(`${data.entry_id}:unadded`, items.length)}`
        : this._empty("unadded_none")}
    </section>`;
  }

  // ---- Sonarr --------------------------------------------------------------

  private _sonarrUpcoming(data: CardData, sonarr: SonarrData): TemplateResult {
    const items = sonarr.upcoming ?? [];
    const posters = this._config?.show_posters !== false;
    return html`<section>
      <h3>
        ${this._t("upcoming_title")}
        ${sonarr.upcoming ? html`<span class="count">${items.length}</span>` : nothing}
      </h3>
      ${items.length
        ? this._limited(
            `${data.entry_id}:upcoming`,
            items,
            (item) => html`<div class="row">
              ${posters ? this._poster(item.poster, "mdi:television") : nothing}
              <div class="main">
                <div class="name">${item.series}</div>
                <div class="sub">
                  ${item.next_episode}${item.title ? html` · ${item.title}` : nothing}
                </div>
              </div>
              <div class="side">
                <div title=${fullDate(this._lang, item.air_date ?? item.date)}>
                  ${relativeDay(this._lang, item.date)}
                </div>
                <div class="sub">${this._t("announced", { count: item.episodes })}</div>
              </div>
            </div>`,
          )
        : this._empty("upcoming_none")}
    </section>`;
  }

  private _sonarrQueue(data: CardData, sonarr: SonarrData): TemplateResult {
    const items = sonarr.queue ?? [];
    return html`<section>
      <h3>
        ${this._t("queue_title")}
        ${sonarr.queue_total !== null
          ? html`<span class="count">${sonarr.queue_total}</span>`
          : nothing}
      </h3>
      ${items.length
        ? this._limited(
            `${data.entry_id}:queue`,
            items,
            (item) => html`<div class="row queue">
              <div class="main">
                <div class="name">
                  ${item.series ?? item.title}${item.episode ? html` ${item.episode}` : nothing}
                </div>
                ${this._progress(item.progress, item.time_left, item.status)}
              </div>
            </div>`,
          )
        : this._empty("queue_none")}
    </section>`;
  }

  private _sonarrWanted(data: CardData, sonarr: SonarrData): TemplateResult {
    const items = sonarr.wanted ?? [];
    return html`<section>
      <h3>
        ${this._t("wanted_title")}
        ${sonarr.wanted_total !== null
          ? html`<span class="count">${sonarr.wanted_total}</span>`
          : nothing}
        <span class="spacer"></span>
        ${items.length ? this._action(data, "search_missing", "search", "mdi:magnify") : nothing}
      </h3>
      ${items.length
        ? this._limited(
            `${data.entry_id}:wanted`,
            items,
            (item) => html`<div class="row">
              <div class="main">
                <div class="name">${item.series}</div>
                <div class="chips">
                  ${item.episodes.slice(0, 3).map((code) => html`<span class="chip">${code}</span>`)}
                  ${item.episodes.length > 3 ? html`<span class="sub">…</span>` : nothing}
                </div>
              </div>
              <div class="side">${this._t("missing", { count: item.missing })}</div>
            </div>`,
          )
        : this._empty("wanted_none")}
    </section>`;
  }

  // ---- Radarr --------------------------------------------------------------

  private _radarrUpcoming(data: CardData, radarr: RadarrData): TemplateResult {
    const items = radarr.upcoming ?? [];
    const posters = this._config?.show_posters !== false;
    return html`<section>
      <h3>
        ${this._t("upcoming_title")}
        ${radarr.upcoming ? html`<span class="count">${items.length}</span>` : nothing}
      </h3>
      ${items.length
        ? this._limited(
            `${data.entry_id}:upcoming`,
            items,
            (item) => html`<div class="row">
              ${posters ? this._poster(item.poster, "mdi:filmstrip") : nothing}
              <div class="main">
                <div class="name">${movieLabel(item)}</div>
                <div class="sub">${this._releaseType(item.release_type)}</div>
              </div>
              <div class="side" title=${fullDate(this._lang, item.date)}>
                ${relativeDay(this._lang, item.date)}
              </div>
            </div>`,
          )
        : this._empty("upcoming_movies_none")}
    </section>`;
  }

  private _radarrQueue(data: CardData, radarr: RadarrData): TemplateResult {
    const items = radarr.queue ?? [];
    return html`<section>
      <h3>
        ${this._t("queue_title")}
        ${radarr.queue_total !== null
          ? html`<span class="count">${radarr.queue_total}</span>`
          : nothing}
      </h3>
      ${items.length
        ? this._limited(
            `${data.entry_id}:queue`,
            items,
            (item) => html`<div class="row queue">
              <div class="main">
                <div class="name">
                  ${item.movie ? movieLabel({ title: item.movie, year: item.year }) : item.title}
                </div>
                ${this._progress(item.progress, item.time_left, item.status)}
              </div>
            </div>`,
          )
        : this._empty("queue_none")}
    </section>`;
  }

  private _radarrWanted(data: CardData, radarr: RadarrData): TemplateResult {
    const items = radarr.wanted ?? [];
    return html`<section>
      <h3>
        ${this._t("wanted_title")}
        ${radarr.wanted_total !== null
          ? html`<span class="count">${radarr.wanted_total}</span>`
          : nothing}
        <span class="spacer"></span>
        ${items.length ? this._action(data, "search_missing", "search", "mdi:magnify") : nothing}
      </h3>
      ${items.length
        ? this._limited(
            `${data.entry_id}:wanted`,
            items,
            (item) => html`<div class="row">
              <div class="main"><div class="name">${movieLabel(item)}</div></div>
            </div>`,
          )
        : this._empty("wanted_movies_none")}
    </section>`;
  }

  private _releaseType(type: string): string {
    const key = `release_${type}` as I18nKey;
    return key in TRANSLATIONS.en ? this._t(key) : type;
  }

  // ---- Shared --------------------------------------------------------------

  private _poster(url: string | null | undefined, icon: string): TemplateResult {
    return url
      ? html`<img
          class="poster"
          src=${url}
          alt=""
          loading="lazy"
          @error=${(ev: Event) => {
            (ev.target as HTMLElement).style.visibility = "hidden";
          }}
        />`
      : html`<div class="poster none"><ha-icon .icon=${icon}></ha-icon></div>`;
  }

  private _progress(
    progress: number,
    timeLeft: string | null,
    status: string | null,
  ): TemplateResult {
    return html`<div class="bar" role="progressbar" aria-valuenow=${progress}
        aria-valuemin="0" aria-valuemax="100">
        <div style="width: ${Math.min(Math.max(progress, 0), 100)}%"></div>
      </div>
      <div class="sub">
        ${Math.round(progress)} %
        ${timeLeft
          ? html` · ${this._t("left", { time: duration(this._lang, timeLeft) })}`
          : nothing}
        ${status ? html` · ${status}` : nothing}
      </div>`;
  }

  private _health(data: CardData): TemplateResult {
    const disks = data.sonarr?.disk_space ?? data.radarr?.disk_space ?? [];
    return html`<section class="footer">
      ${data.health.length
        ? data.health.map(
            (item) => html`<div class="row">
              <ha-icon
                class=${item.type === "error" ? "error" : "warn"}
                icon="mdi:alert-outline"
              ></ha-icon>
              <div class="main">
                <div>${item.message}</div>
                ${item.source ? html`<div class="sub">${item.source}</div>` : nothing}
              </div>
              ${item.wiki_url
                ? html`<a class="side" href=${item.wiki_url} target="_blank" rel="noreferrer"
                    >${this._t("more_info")}</a
                  >`
                : nothing}
            </div>`,
          )
        : html`<div class="healthy">
            <ha-icon icon="mdi:check-circle-outline"></ha-icon>${this._t("health_none")}
            ${data.sonarr?.series_count != null
              ? html`<span class="sub"
                  >· ${this._t("series_count", { count: data.sonarr.series_count })}</span
                >`
              : nothing}
            ${data.radarr?.movies_count != null
              ? html`<span class="sub"
                  >· ${this._t("movies_count", { count: data.radarr.movies_count })}</span
                >`
              : nothing}
          </div>`}
      ${disks.map(
        (disk) => html`<div class="disk">
          <div class="disk-head">
            <span>${disk.path}</span>
            <span class="sub">
              ${disk.free !== null ? this._t("disk_free", { free: bytes(this._lang, disk.free) }) : ""}
              ${disk.total ? html` / ${bytes(this._lang, disk.total)}` : nothing}
            </span>
          </div>
          ${disk.free_percent !== null
            ? html`<div class="bar ${disk.free_percent < 10 ? "low" : ""}">
                <div style="width: ${100 - disk.free_percent}%"></div>
              </div>`
            : nothing}
        </div>`,
      )}
    </section>`;
  }

  private _renderSection(section: SectionId, data: CardData): TemplateResult | typeof nothing {
    const prowlarr = data.prowlarr;
    const sonarr = data.sonarr;
    const radarr = data.radarr;
    switch (section) {
      case "indexers":
        return prowlarr ? this._prowlarrIndexers(data, prowlarr) : nothing;
      case "unadded":
        return prowlarr ? this._prowlarrUnadded(data, prowlarr) : nothing;
      case "upcoming":
        if (radarr) return this._radarrUpcoming(data, radarr);
        return sonarr ? this._sonarrUpcoming(data, sonarr) : nothing;
      case "queue":
        if (radarr) return this._radarrQueue(data, radarr);
        return sonarr ? this._sonarrQueue(data, sonarr) : nothing;
      case "wanted":
        if (radarr) return this._radarrWanted(data, radarr);
        return sonarr ? this._sonarrWanted(data, sonarr) : nothing;
      case "health":
        return this._health(data);
    }
  }

  private _renderTab(entryId: string): TemplateResult {
    const tab = this._tabs[entryId];
    if (!tab?.data) {
      if (tab?.error) {
        return html`<div class="message error">
          ${this._t("error", { name: entryId, error: tab.error })}
        </div>`;
      }
      return html`<div class="message">${this._t("loading")}</div>`;
    }
    const data = tab.data;
    return html`
      ${!data.available || tab.error
        ? html`<div class="message warn">${tab.error ?? this._t("unavailable")}</div>`
        : nothing}
      ${this._sections(data.app_type).map((section) => this._renderSection(section, data))}
      <div class="actions">
        ${data.app_type === "prowlarr"
          ? this._action(data, "test_all_indexers", "test_all", "mdi:check-network-outline")
          : nothing}
        ${data.app_type === "sonarr" || data.app_type === "radarr"
          ? this._action(data, "rss_sync", "rss_sync", "mdi:rss")
          : nothing}
        ${this._action(data, "refresh", "refresh", "mdi:refresh")}
      </div>
    `;
  }

  protected override render(): TemplateResult {
    if (!this._config || !this.hass) return html``;
    const ids = configEntries(this._config);
    if (!ids.length) {
      return html`<ha-card><div class="message">${this._t("no_entry")}</div></ha-card>`;
    }
    const selected = ids[Math.min(this._selected, ids.length - 1)];
    return html`<ha-card>
      ${this._config.title ? html`<h1 class="title">${this._config.title}</h1>` : nothing}
      ${ids.length > 1
        ? html`<div class="tabs" role="tablist">
            ${ids.map((id, index) => {
              const data = this._tabs[id]?.data;
              const problems = data ? data.health.length : 0;
              return html`<button
                role="tab"
                class="tab ${id === selected ? "selected" : ""}"
                aria-selected=${id === selected}
                @click=${() => {
                  this._selected = index;
                }}
              >
                <ha-icon .icon=${APP_ICONS[data?.app_type ?? ""] ?? "mdi:application"}></ha-icon>
                <span>${data?.title ?? "…"}</span>
                ${problems ? html`<span class="dot"></span>` : nothing}
              </button>`;
            })}
          </div>`
        : nothing}
      <div class="content">${this._renderTab(selected)}</div>
    </ha-card>`;
  }

  static override styles = css`
    :host {
      --haarr-ok: var(--success-color, #43a047);
      --haarr-warn: var(--warning-color, #ffa600);
      --haarr-error: var(--error-color, #db4437);
    }
    ha-card {
      overflow: hidden;
    }
    .title {
      margin: 0;
      padding: 16px 16px 0;
      font-size: var(--ha-card-header-font-size, 1.4em);
      font-weight: var(--ha-font-weight-normal, 400);
      color: var(--ha-card-header-color, var(--primary-text-color));
    }
    .tabs {
      display: flex;
      gap: 4px;
      padding: 8px 8px 0;
      border-bottom: 1px solid var(--divider-color);
      overflow-x: auto;
    }
    .tab {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 8px 12px;
      border: none;
      border-bottom: 2px solid transparent;
      background: none;
      color: var(--secondary-text-color);
      font: inherit;
      cursor: pointer;
      white-space: nowrap;
    }
    .tab.selected {
      color: var(--primary-color);
      border-bottom-color: var(--primary-color);
    }
    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--haarr-error);
    }
    .content {
      padding: 8px 16px 12px;
    }
    section + section {
      border-top: 1px solid var(--divider-color);
    }
    section {
      padding: 8px 0;
    }
    h3 {
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 4px 0 8px;
      font-size: 1em;
      font-weight: var(--ha-font-weight-medium, 500);
    }
    .count {
      padding: 0 8px;
      border-radius: 10px;
      background: var(--secondary-background-color);
      color: var(--secondary-text-color);
      font-size: 0.85em;
    }
    .spacer {
      flex: 1;
    }
    .pills {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .pill {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      min-width: 88px;
      padding: 6px 12px;
      border: 1px solid var(--divider-color);
      border-left: 4px solid var(--haarr-ok);
      border-radius: 8px;
      background: none;
      color: var(--primary-text-color);
      font: inherit;
      cursor: pointer;
      text-align: left;
    }
    .pills + h3 {
      margin-top: 12px;
    }
    .pill.warn {
      border-left-color: var(--haarr-warn);
    }
    .pill.error {
      border-left-color: var(--haarr-error);
    }
    .pill .value {
      font-size: 1.2em;
      font-weight: var(--ha-font-weight-medium, 500);
    }
    .pill .label,
    .sub {
      color: var(--secondary-text-color);
      font-size: 0.85em;
    }
    .row {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 6px 0;
    }
    .main {
      flex: 1;
      min-width: 0;
    }
    .name {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .side {
      text-align: right;
      white-space: nowrap;
    }
    .poster {
      width: 40px;
      height: 60px;
      flex: none;
      border-radius: 4px;
      object-fit: cover;
      background: var(--secondary-background-color);
    }
    .poster.none {
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--secondary-text-color);
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 2px;
    }
    .chip {
      padding: 0 6px;
      border-radius: 4px;
      background: var(--secondary-background-color);
      font-size: 0.8em;
    }
    .bar {
      height: 6px;
      margin: 4px 0 2px;
      border-radius: 3px;
      background: var(--secondary-background-color);
      overflow: hidden;
    }
    .bar > div {
      height: 100%;
      background: var(--primary-color);
    }
    .bar.low > div {
      background: var(--haarr-error);
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th,
    td {
      padding: 4px 6px 4px 0;
      text-align: left;
      vertical-align: top;
    }
    th {
      color: var(--secondary-text-color);
      font-weight: var(--ha-font-weight-normal, 400);
      font-size: 0.85em;
    }
    tbody tr + tr td {
      border-top: 1px solid var(--divider-color);
    }
    a {
      color: var(--primary-color);
      text-decoration: none;
    }
    .disk {
      padding: 4px 0;
    }
    .disk-head {
      display: flex;
      justify-content: space-between;
      gap: 8px;
    }
    .healthy {
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--secondary-text-color);
    }
    .healthy ha-icon,
    ha-icon.ok {
      color: var(--haarr-ok);
    }
    ha-icon.warn {
      color: var(--haarr-warn);
    }
    ha-icon.error {
      color: var(--haarr-error);
    }
    .empty,
    .message {
      padding: 8px 0;
      color: var(--secondary-text-color);
    }
    .message.warn {
      color: var(--haarr-warn);
    }
    .message.error {
      color: var(--haarr-error);
    }
    .actions {
      display: flex;
      flex-wrap: wrap;
      justify-content: flex-end;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--divider-color);
    }
    .action {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 6px 10px;
      border: none;
      border-radius: 18px;
      background: none;
      color: var(--primary-color);
      font: inherit;
      font-weight: var(--ha-font-weight-medium, 500);
      cursor: pointer;
    }
    .action:hover {
      background: var(--secondary-background-color);
    }
    .action[disabled] {
      opacity: 0.6;
      cursor: progress;
    }
    .action ha-icon {
      --mdc-icon-size: 18px;
    }
    .link {
      border: none;
      background: none;
      color: var(--primary-color);
      font: inherit;
      cursor: pointer;
      padding: 4px 0;
    }
    .link.muted {
      color: var(--secondary-text-color);
    }
    td.add {
      text-align: end;
      white-space: nowrap;
    }
    td.add.confirm {
      white-space: normal;
    }
    td.add .link {
      margin-inline-start: 8px;
    }
    .notice {
      margin: 4px 0 8px;
      font-size: 0.9em;
    }
    .notice.ok {
      color: var(--haarr-ok);
    }
    .notice.warn {
      color: var(--haarr-warn);
    }
    @media (max-width: 450px) {
      .content {
        padding: 8px 12px 12px;
      }
      .narrow {
        display: none;
      }
    }
  `;
}

if (!customElements.get("haarr-card")) {
  customElements.define("haarr-card", HaarrCard);
  const cards = ((window as unknown as { customCards?: unknown[] }).customCards ??= []);
  cards.push({
    type: "haarr-card",
    name: "HAarr",
    description:
      "Prowlarr, Sonarr and Radarr: indexers, upcoming episodes and movies, downloads, missing.",
    preview: false,
    documentationURL: "https://github.com/lunarok/ha-haarr/blob/main/docs/en/card.md",
  });
  console.info(`%c HAARR-CARD %c ${CARD_VERSION} `, "color: white; background: #3f51b5", "");
}
