// Frappe's timestamps are the site's local time without a zone
// ("2026-12-20T12:04:31"): shown as they are, in the reader's date and time
// format.
import { formatDate, formatTime } from "@shared/utils";

export function formatTimestamp(value: string | null | undefined, locale: string): string {
  if (!value) return "";
  const [date = "", time = ""] = value.replace(" ", "T").split("T");
  const clock = time.slice(0, 5);
  return clock
    ? `${formatDate(date, locale)} ${formatTime(clock, locale)}`
    : formatDate(date, locale);
}
