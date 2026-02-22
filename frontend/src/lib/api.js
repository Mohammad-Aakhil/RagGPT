const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...options.headers,
    },
    ...options,
  });

  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    const detail = typeof body === "object" && body !== null ? body.detail : body;
    throw new Error(detail || `Request failed with status ${response.status}`);
  }

  return body;
}

export async function uploadPdf(file) {
  const formData = new FormData();
  formData.append("file", file);
  return apiRequest("/upload", {
    method: "POST",
    body: formData,
  });
}

export async function askQuestion(question, selectedDocumentId = null) {
  const payload = {
    question,
    selected_document_id: selectedDocumentId,
  };
  return apiRequest("/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export { API_BASE_URL };
