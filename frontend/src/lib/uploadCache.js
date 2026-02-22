const CACHE_KEY = "mygpt_uploads_cache_v1";
const CACHE_TTL_MS = 30 * 60 * 1000;

function readRawCache() {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function writeRawCache(items) {
  localStorage.setItem(CACHE_KEY, JSON.stringify(items));
}

function pruneExpired(items) {
  const now = Date.now();
  return items.filter((item) => typeof item?.cachedAt === "number" && now - item.cachedAt <= CACHE_TTL_MS);
}

export function getCachedUploads() {
  const pruned = pruneExpired(readRawCache()).sort((a, b) => b.cachedAt - a.cachedAt);
  writeRawCache(pruned);
  return pruned;
}

export function addCachedUpload({ id, name, sizeBytes = 0, status = "Processed" }) {
  const next = [
    {
      id: id || `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      name,
      sizeBytes,
      status,
      cachedAt: Date.now(),
      icon: "picture_as_pdf",
    },
    ...getCachedUploads(),
  ];
  writeRawCache(next);
  return next;
}

export function removeCachedUpload(id) {
  const next = getCachedUploads().filter((item) => item.id !== id);
  writeRawCache(next);
  return next;
}

export function formatRelativeTime(timestamp) {
  const diffMs = Date.now() - timestamp;
  const diffMin = Math.floor(diffMs / 60000);
  if (diffMin < 1) return "Just now";
  if (diffMin < 60) return `${diffMin} min ago`;
  const diffHours = Math.floor(diffMin / 60);
  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? "s" : ""} ago`;
  return "1+ day ago";
}

export function formatFileSize(sizeBytes = 0) {
  if (sizeBytes < 1024) return `${sizeBytes} B`;
  if (sizeBytes < 1024 * 1024) return `${(sizeBytes / 1024).toFixed(1)} KB`;
  return `${(sizeBytes / (1024 * 1024)).toFixed(1)} MB`;
}

export { CACHE_TTL_MS };
