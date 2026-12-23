// Frappe's datetimes are the site's local time without a zone; the date-time
// picker holds UTC instants. A site datetime becomes an instant read on the
// device's clock, and the server turns instants back into site time
// (tcf_governance_shared.dates.local): exact while the device and the site
// share a time zone.
//
// TODO(core): the boot could carry the site's time zone, for the picker's
// `zone` and an exact conversion; a candidate for core's shared/utils.
export function toInstant(value: string | null | undefined): string | null {
  if (!value) return null;
  const date = new Date(value.replace(" ", "T"));
  return Number.isNaN(date.getTime()) ? null : date.toISOString();
}
