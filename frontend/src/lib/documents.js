export function formatFileSize(sizeBytes = 0) {
  if (sizeBytes < 1024) return `${sizeBytes} B`;
  if (sizeBytes < 1024 * 1024) return `${(sizeBytes / 1024).toFixed(1)} KB`;
  return `${(sizeBytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function formatRelativeTimeFromIso(timestamp) {
  if (!timestamp) return "Unknown";

  const parsed = Date.parse(timestamp);
  if (Number.isNaN(parsed)) return "Unknown";

  const diffMs = Date.now() - parsed;
  const diffMin = Math.floor(diffMs / 60000);
  if (diffMin < 1) return "Just now";
  if (diffMin < 60) return `${diffMin} min ago`;
  const diffHours = Math.floor(diffMin / 60);
  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? "s" : ""} ago`;
  const diffDays = Math.floor(diffHours / 24);
  if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? "s" : ""} ago`;
  return new Date(parsed).toLocaleDateString();
}

export function normalizeDocuments(payload) {
  const documents = Array.isArray(payload?.documents) ? payload.documents : [];
  return documents.map((item) => ({
    id: item.id,
    name: item.filename,
    sizeBytes: Number(item.file_size_bytes) || 0,
    pageCount: Number(item.page_count) || 0,
    chunkCount: Number(item.chunk_count) || 0,
    createdAt: item.created_at,
    status: "Processed",
    icon: item.filename?.toLowerCase().endsWith(".pdf") ? "picture_as_pdf" : "description",
  }));
}
