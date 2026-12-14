import { beforeEach, describe, expect, it, vi } from "vitest";
import "../src/haarr-card";
import { configEntries, type HaarrCard } from "../src/haarr-card";
import { editorSchema } from "../src/editor";
import { bytes, duration, relativeDay } from "../src/format";
import { TRANSLATIONS, localize } from "../src/i18n";
import type { HomeAssistant } from "../src/types";
import { PROWLARR, RADARR, SONARR } from "./fixtures";

function makeHass(language = "en"): HomeAssistant & {
  callService: ReturnType<typeof vi.fn>;
} {
  const data: Record<string, unknown> = { p1: PROWLARR, s1: SONARR, r1: RADARR };
  return {
    states: {
      "sensor.sonarr_upcoming_series": {
        entity_id: "sensor.sonarr_upcoming_series",
        state: "2",
        last_updated: "2026-12-14T12:00:00Z",
        attributes: {},
      },
    },
    locale: { language },
    callWS: vi.fn(async (msg: Record<string, unknown>) => {
      if (msg.type === "haarr/entries") {
        return [
          { entry_id: "p1", title: "Prowlarr", app_type: "prowlarr", loaded: true },
          { entry_id: "s1", title: "Sonarr", app_type: "sonarr", loaded: true },
        ];
      }
      const result = data[msg.entry_id as string];
      if (!result) throw { code: "not_found", message: "Unknown HAarr entry" };
      return result;
    }) as HomeAssistant["callWS"],
    callService: vi.fn(async () => undefined),
  };
}

async function render(
  config: Record<string, unknown>,
  hass = makeHass(),
): Promise<HaarrCard> {
  const card = document.createElement("haarr-card") as HaarrCard;
  card.setConfig({ type: "custom:haarr-card", ...config });
  card.hass = hass;
  document.body.appendChild(card);
  await card.updateComplete;
  // Let the websocket answers arrive, then render them.
  await new Promise((resolve) => setTimeout(resolve, 0));
  await card.updateComplete;
  return card;
}

function text(card: HaarrCard): string {
  return (card.shadowRoot?.textContent ?? "").replace(/\s+/g, " ");
}

beforeEach(() => {
  document.body.innerHTML = "";
});

describe("haarr-card", () => {
  it("is registered for the card picker", () => {
    const cards = (window as unknown as { customCards: { type: string }[] }).customCards;
    expect(cards.map((card) => card.type)).toContain("haarr-card");
    expect(customElements.get("haarr-card-editor")).toBeDefined();
  });

  it("reads entry or entries", () => {
    expect(configEntries({ type: "x", entry: "a" })).toEqual(["a"]);
    expect(configEntries({ type: "x", entry: "a", entries: ["b", "c"] })).toEqual(["b", "c"]);
    expect(configEntries({ type: "x" })).toEqual([]);
  });

  it("rejects unknown sections", () => {
    const card = document.createElement("haarr-card") as HaarrCard;
    expect(() => card.setConfig({ type: "x", sections: ["nope" as never] })).toThrow();
  });

  it("asks for an application when none is set", async () => {
    const card = await render({});
    expect(text(card)).toContain("Choose a HAarr application");
  });

  it("renders the Prowlarr tab", async () => {
    const card = await render({ entry: "p1", max_items: 10 });
    const content = text(card);
    expect(content).toContain("4/5");
    expect(content).toContain("Broken Indexer");
    expect(content).toContain("Public indexers not added");
    expect(content).toContain("public1.example.com");
    // Limited to max_items, with a toggle.
    expect(card.shadowRoot?.querySelectorAll("tbody tr").length).toBe(10);
    expect(content).toContain("Show 2 more");
    (card.shadowRoot?.querySelector("button.more") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(card.shadowRoot?.querySelectorAll("tbody tr").length).toBe(12);
    // No tab bar for a single application.
    expect(card.shadowRoot?.querySelector(".tabs")).toBeNull();
  });

  it("switches tabs and renders Sonarr in French", async () => {
    const card = await render({ entries: ["p1", "s1"], title: "Médias" }, makeHass("fr"));
    const tabs = card.shadowRoot?.querySelectorAll<HTMLButtonElement>(".tab");
    expect(tabs?.length).toBe(2);
    expect(text(card)).toContain("Médias");
    expect(text(card)).toContain("Indexeurs publics non ajoutés");
    tabs?.[1].click();
    await card.updateComplete;
    const content = text(card);
    expect(content).toContain("À venir");
    expect(content).toContain("Example Show");
    expect(content).toContain("S02E03 · Third");
    expect(content).toContain("3 annoncé(s)");
    expect(content).toContain("En téléchargement");
    expect(content).toContain("43 %");
    expect(content).toContain("Manquants");
    expect(content).toContain("4 manquant(s)");
    expect(content).toContain("No indexer available");
    expect(content).toContain("/tv");
    expect(card.shadowRoot?.querySelectorAll("img.poster").length).toBe(1);
    // A problem is flagged on the tab.
    expect(tabs?.[1].querySelector(".dot")).not.toBeNull();
  });

  it("renders the Radarr tab in French", async () => {
    const hass = makeHass("fr");
    const card = await render({ entry: "r1" }, hass);
    const content = text(card);
    expect(content).toContain("Example Movie (2026)");
    expect(content).toContain("Numérique");
    expect(content).toContain("Another Film");
    expect(content).toContain("Au cinéma");
    expect(content).toContain("60 %");
    expect(content).toContain("Zulu Classic (1990)");
    expect(content).toContain("5 films");
    expect(content).toContain("/movies");
    expect(card.shadowRoot?.querySelectorAll("img.poster").length).toBe(1);
    const buttons = [...(card.shadowRoot?.querySelectorAll<HTMLButtonElement>("button.action") ?? [])];
    expect(buttons.map((b) => b.textContent?.trim())).toEqual([
      "Rechercher",
      "Synchro RSS",
      "Relire",
    ]);
    buttons[0].click();
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(hass.callService).toHaveBeenCalledWith("button", "press", {
      entity_id: "button.radarr_search_missing",
    });
  });

  it("follows the chosen sections and hides posters", async () => {
    const card = await render({
      entry: "s1",
      sections: ["wanted", "upcoming"],
      show_posters: false,
    });
    const content = text(card);
    expect(content.indexOf("Missing")).toBeLessThan(content.indexOf("Upcoming"));
    expect(content).not.toContain("Downloading");
    expect(card.shadowRoot?.querySelectorAll(".poster").length).toBe(0);
  });

  it("presses the application buttons", async () => {
    const hass = makeHass();
    const card = await render({ entry: "s1" }, hass);
    const search = [...(card.shadowRoot?.querySelectorAll<HTMLButtonElement>("button.action") ?? [])]
      .find((button) => button.textContent?.includes("Search"));
    search?.click();
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(hass.callService).toHaveBeenCalledWith("button", "press", {
      entity_id: "button.sonarr_search_missing",
    });
  });

  it("adds an unadded indexer after confirmation, for admins only", async () => {
    const guest = await render({ entry: "p1", sections: ["unadded"] });
    expect(guest.shadowRoot?.querySelector("td.add")).toBeNull();

    const hass = { ...makeHass(), user: { is_admin: true } };
    const card = await render({ entry: "p1", sections: ["unadded"] }, hass);
    const add = card.shadowRoot?.querySelector<HTMLButtonElement>("td.add button");
    expect(add?.textContent).toContain("Add");
    add?.click();
    await card.updateComplete;
    // Nothing is sent before the confirmation.
    expect(hass.callService).not.toHaveBeenCalled();
    expect(text(card)).toContain("Add Public 01 to Prowlarr?");
    const yes = card.shadowRoot?.querySelector<HTMLButtonElement>("td.add.confirm button");
    yes?.click();
    await new Promise((resolve) => setTimeout(resolve, 0));
    await card.updateComplete;
    expect(hass.callService).toHaveBeenCalledWith("haarr", "add_indexer", {
      config_entry_id: "p1",
      name: "public1",
    });
    expect(text(card)).toContain("Public 01 added to Prowlarr.");
  });

  it("shows why an indexer was not added", async () => {
    const hass = { ...makeHass(), user: { is_admin: true } };
    hass.callService.mockRejectedValueOnce({ message: "site down" });
    const card = await render({ entry: "p1", sections: ["unadded"] }, hass);
    card.shadowRoot?.querySelector<HTMLButtonElement>("td.add button")?.click();
    await card.updateComplete;
    card.shadowRoot?.querySelectorAll<HTMLButtonElement>("td.add.confirm button")[1]?.click();
    await card.updateComplete;
    expect(text(card)).not.toContain("to Prowlarr?");
    card.shadowRoot?.querySelector<HTMLButtonElement>("td.add button")?.click();
    await card.updateComplete;
    card.shadowRoot?.querySelector<HTMLButtonElement>("td.add.confirm button")?.click();
    await new Promise((resolve) => setTimeout(resolve, 0));
    await card.updateComplete;
    expect(text(card)).toContain("Public 01 was not added: site down");
  });

  it("reads the data again when an entity changes", async () => {
    const hass = makeHass();
    const card = await render({ entry: "s1" }, hass);
    const calls = (hass.callWS as ReturnType<typeof vi.fn>).mock.calls.length;
    card.hass = { ...hass };
    await card.updateComplete;
    expect((hass.callWS as ReturnType<typeof vi.fn>).mock.calls.length).toBe(calls);
    card.hass = {
      ...hass,
      states: {
        "sensor.sonarr_upcoming_series": {
          ...hass.states["sensor.sonarr_upcoming_series"],
          last_updated: "2026-12-14T13:00:00Z",
        },
      },
    };
    await card.updateComplete;
    expect((hass.callWS as ReturnType<typeof vi.fn>).mock.calls.length).toBe(calls + 1);
  });

  it("shows an error for an unknown entry", async () => {
    const card = await render({ entry: "missing" });
    expect(text(card)).toContain("Unknown HAarr entry");
  });
});

describe("helpers", () => {
  it("has the same texts in English and French", () => {
    expect(Object.keys(TRANSLATIONS.fr).sort()).toEqual(Object.keys(TRANSLATIONS.en).sort());
    expect(localize("fr-FR", "missing", { count: 3 })).toBe("3 manquant(s)");
    expect(localize("de", "missing", { count: 3 })).toBe("3 missing");
  });

  it("formats dates, durations and sizes", () => {
    const now = new Date(2026, 11, 14, 12);
    expect(relativeDay("en", "2026-12-14", now)).toBe("today");
    expect(relativeDay("en", "2026-12-15", now)).toBe("tomorrow");
    expect(relativeDay("fr", "2026-12-19", now)).toBe("dans 5 jours");
    expect(relativeDay("en", "2027-02-17", now)).toContain("2027");
    expect(duration("en", "00:12:34")).toBe("12m");
    expect(duration("en", "1.02:03:04")).toBe("1d 2h");
    expect(bytes("en", 500e9)).toBe("500 GB");
    expect(bytes("en", 1.8e12)).toBe("1.8 TB");
  });

  it("builds the editor schema", () => {
    const schema = editorSchema("fr", [
      { entry_id: "p1", title: "Prowlarr", app_type: "prowlarr", loaded: true },
    ]);
    expect(schema.map((item) => item.name)).toEqual([
      "entries",
      "title",
      "sections",
      "max_items",
      "show_posters",
    ]);
  });
});
