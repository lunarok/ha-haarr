// Formatting helpers: relative dates, durations, sizes.

const DAY = 86_400_000;

function startOfDay(date: Date): number {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime();
}

/** Parse a local ``YYYY-MM-DD`` date (not as UTC, unlike ``new Date()``). */
export function parseLocalDate(value: string): Date | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!match) return null;
  return new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
}

/** "today", "tomorrow", "in 5 days", or a short date beyond two weeks. */
export function relativeDay(lang: string, value: string | null, now = new Date()): string {
  if (!value) return "";
  const date = parseLocalDate(value) ?? new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const days = Math.round((startOfDay(date) - startOfDay(now)) / DAY);
  if (Math.abs(days) <= 14) {
    return new Intl.RelativeTimeFormat(lang, { numeric: "auto" }).format(days, "day");
  }
  return new Intl.DateTimeFormat(lang, {
    day: "numeric",
    month: "short",
    year: date.getFullYear() === now.getFullYear() ? undefined : "numeric",
  }).format(date);
}

/** "in 3 hours", "in 2 days" for an instant. */
export function relativeTime(lang: string, value: string | null, now = new Date()): string {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const minutes = Math.round((date.getTime() - now.getTime()) / 60_000);
  const rtf = new Intl.RelativeTimeFormat(lang, { numeric: "auto" });
  if (Math.abs(minutes) < 60) return rtf.format(minutes, "minute");
  const hours = Math.round(minutes / 60);
  if (Math.abs(hours) < 48) return rtf.format(hours, "hour");
  return rtf.format(Math.round(hours / 24), "day");
}

/** Full local date and time, for tooltips. */
export function fullDate(lang: string, value: string | null): string {
  if (!value) return "";
  const date = parseLocalDate(value) ?? new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(lang, {
    dateStyle: "full",
    timeStyle: parseLocalDate(value) ? undefined : "short",
  }).format(date);
}

/** Sonarr time left (``1.02:03:04`` or ``00:12:34``) as "1 d 2 h" or "12 min". */
export function duration(lang: string, value: string | null): string {
  if (!value) return "";
  const match = /^(?:(\d+)\.)?(\d+):(\d+):(\d+)/.exec(value);
  if (!match) return value;
  const days = Number(match[1] ?? 0);
  const hours = Number(match[2]);
  const minutes = Number(match[3]);
  const unit = (amount: number, name: "day" | "hour" | "minute") =>
    new Intl.NumberFormat(lang, { style: "unit", unit: name, unitDisplay: "narrow" }).format(
      amount,
    );
  if (days) return `${unit(days, "day")} ${unit(hours, "hour")}`;
  if (hours) return `${unit(hours, "hour")} ${unit(minutes, "minute")}`;
  return unit(Math.max(minutes, 1), "minute");
}

/** Bytes as "512 GB" / "1.8 TB" (decimal units, like Sonarr). */
export function bytes(lang: string, value: number | null): string {
  if (value === null || value === undefined) return "";
  const units = ["byte", "kilobyte", "megabyte", "gigabyte", "terabyte", "petabyte"];
  let amount = value;
  let index = 0;
  while (amount >= 1000 && index < units.length - 1) {
    amount /= 1000;
    index += 1;
  }
  return new Intl.NumberFormat(lang, {
    style: "unit",
    unit: units[index],
    unitDisplay: "short",
    maximumFractionDigits: amount < 10 ? 1 : 0,
  }).format(amount);
}

/** Host of an address, for link texts. */
export function host(url: string): string {
  try {
    return new URL(url).host;
  } catch {
    return url;
  }
}
