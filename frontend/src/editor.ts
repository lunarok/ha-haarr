// Visual editor of the HAarr card, built on Home Assistant's own ha-form.

import { LitElement, html, nothing, type TemplateResult } from "lit";
import { language, localize, type I18nKey } from "./i18n";
import type { EntrySummary, HaarrCardConfig, HomeAssistant, SectionId } from "./types";

const SECTIONS: SectionId[] = ["indexers", "unadded", "upcoming", "queue", "wanted", "health"];

interface SchemaItem {
  name: string;
  selector: Record<string, unknown>;
}

/** The ha-form schema of the editor. */
export function editorSchema(lang: string, entries: EntrySummary[]): SchemaItem[] {
  return [
    {
      name: "entries",
      selector: {
        select: {
          multiple: true,
          reorder: true,
          mode: "list",
          options: entries.map((entry) => ({
            value: entry.entry_id,
            label: `${entry.title} (${entry.app_type})`,
          })),
        },
      },
    },
    { name: "title", selector: { text: {} } },
    {
      name: "sections",
      selector: {
        select: {
          multiple: true,
          reorder: true,
          mode: "list",
          options: SECTIONS.map((section) => ({
            value: section,
            label: localize(lang, `sec_${section}` as I18nKey),
          })),
        },
      },
    },
    { name: "max_items", selector: { number: { min: 1, max: 100, mode: "box" } } },
    { name: "show_posters", selector: { boolean: {} } },
  ];
}

const LABELS: Record<string, I18nKey> = {
  entries: "ed_entries",
  title: "ed_title",
  sections: "ed_sections",
  max_items: "ed_max_items",
  show_posters: "ed_show_posters",
};

export class HaarrCardEditor extends LitElement {
  static override properties = {
    hass: { attribute: false },
    _config: { state: true },
    _entries: { state: true },
  };

  hass?: HomeAssistant;
  _config?: HaarrCardConfig;
  _entries: EntrySummary[] = [];
  private _loaded = false;

  setConfig(config: HaarrCardConfig): void {
    // The editor always writes `entries`, even for a card made with `entry`.
    const { entry, ...rest } = config;
    this._config = {
      ...rest,
      entries: rest.entries?.length ? rest.entries : entry ? [entry] : [],
    };
  }

  protected override willUpdate(): void {
    if (this.hass && !this._loaded) {
      this._loaded = true;
      this.hass
        .callWS<EntrySummary[]>({ type: "haarr/entries" })
        .then((entries) => {
          this._entries = entries;
        })
        .catch(() => {
          this._entries = [];
        });
    }
  }

  protected override render(): TemplateResult | typeof nothing {
    if (!this.hass || !this._config) return nothing;
    const lang = language(this.hass);
    const data = {
      show_posters: true,
      sections: SECTIONS,
      max_items: 10,
      ...this._config,
    };
    return html`<ha-form
      .hass=${this.hass}
      .data=${data}
      .schema=${editorSchema(lang, this._entries)}
      .computeLabel=${(item: SchemaItem) => localize(lang, LABELS[item.name])}
      @value-changed=${this._changed}
    ></ha-form>`;
  }

  private _changed(ev: CustomEvent<{ value: HaarrCardConfig }>): void {
    ev.stopPropagation();
    const config: HaarrCardConfig = { ...ev.detail.value };
    if (!config.title) delete config.title;
    this._config = config;
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config },
        bubbles: true,
        composed: true,
      }),
    );
  }
}

if (!customElements.get("haarr-card-editor")) {
  customElements.define("haarr-card-editor", HaarrCardEditor);
}
