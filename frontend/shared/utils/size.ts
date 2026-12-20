// File sizes in MiB, as the file policies declare them (guide 208 §3).
export const MiB = 1024 * 1024;

/** BYTES as MiB, one decimal at most: "12.5 MiB". */
export function formatMiB(bytes: number, locale: string): string {
  return `${(bytes / MiB).toLocaleString(locale, { maximumFractionDigits: 1 })} MiB`;
}
