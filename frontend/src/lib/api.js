import { clearAuthToken, clearStoredUserEmail, getAuthToken, setAuthToken, setStoredUserEmail } from "./auth";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

async function apiRequest(path, options = {}) {
  const token = getAuthToken();
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
    ...options,
  });

  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    if (response.status === 401) {
      clearAuthToken();
      clearStoredUserEmail();
    }
    const detail = typeof body === "object" && body !== null ? body.detail : body;
    throw new Error(detail || `Request failed with status ${response.status}`);
  }

  return body;
}

export async function registerUser(email, password) {
  const normalizedEmail = email.trim().toLowerCase();
  await apiRequest("/register", {
    method: "POST",
    body: JSON.stringify({ email: normalizedEmail, password }),
  });
  const loginResult = await loginUser(normalizedEmail, password);
  return loginResult;
}

export async function loginUser(email, password) {
  const normalizedEmail = email.trim().toLowerCase();
  const result = await apiRequest("/login", {
    method: "POST",
    body: JSON.stringify({ email: normalizedEmail, password }),
  });
  if (result?.access_token) {
    setAuthToken(result.access_token);
    setStoredUserEmail(normalizedEmail);
  }
  return result;
}

export async function getDocuments() {
  return apiRequest("/documents", {
    method: "GET",
  });
}

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);
  return apiRequest("/upload", {
    method: "POST",
    body: formData,
  });
}

export async function deleteDocument(documentId) {
  return apiRequest(`/documents/${encodeURIComponent(documentId)}`, { method: "DELETE" });
}

export async function getChatHistory() {
  return apiRequest("/chat/history", { method: "GET" });
}

export async function clearChatHistory() {
  return apiRequest("/chat/history", { method: "DELETE" });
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
