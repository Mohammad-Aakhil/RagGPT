const TOKEN_KEY = "mygpt_access_token";
const EMAIL_KEY = "mygpt_user_email";

export function getAuthToken() {
  return localStorage.getItem(TOKEN_KEY) || "";
}

export function setAuthToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearAuthToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function isAuthenticated() {
  return Boolean(getAuthToken());
}

export function getStoredUserEmail() {
  return localStorage.getItem(EMAIL_KEY) || "";
}

export function setStoredUserEmail(email) {
  localStorage.setItem(EMAIL_KEY, email);
}

export function clearStoredUserEmail() {
  localStorage.removeItem(EMAIL_KEY);
}

export function logout() {
  clearAuthToken();
  clearStoredUserEmail();
}
