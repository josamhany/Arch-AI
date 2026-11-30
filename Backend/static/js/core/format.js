/* =====================================================================
   format.js — Formatting helpers
   ===================================================================== */

export function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function formatDateTime(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatBytes(bytes) {
  if (!bytes || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const idx = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  const val = bytes / 1024 ** idx;
  return `${val.toFixed(idx === 0 ? 0 : 1)} ${units[idx]}`;
}

export function formatPct(n) {
  const num = Number(n);
  if (Number.isNaN(num)) return "0%";
  return `${Math.max(0, Math.min(100, Math.round(num)))}%`;
}

export function humanizeKey(key) {
  if (!key) return "—";
  return String(key)
    .replace(/[._]/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export function truncate(text, n = 120) {
  const str = String(text || "");
  if (str.length <= n) return str;
  return `${str.slice(0, n - 1)}…`;
}
