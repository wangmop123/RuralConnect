// Small helper functions for login info stored in the browser

export function saveAuth(data) {
  localStorage.setItem("access", data.access);
  localStorage.setItem("refresh", data.refresh);
  localStorage.setItem(
    "user",
    JSON.stringify({ username: data.username, role: data.role, name: data.name })
  );
}

export function getUser() {
  if (typeof window === "undefined") return null;
  const text = localStorage.getItem("user");
  return text ? JSON.parse(text) : null;
}

export function logout() {
  localStorage.clear();
}

// Each role has its own dashboard
export function dashboardPath(role) {
  return role === "ADMIN" ? "/admin/dashboard" : "/healthpost/dashboard";
}

// Turns a Django error response into a simple text message
export function errorText(err) {
  const data = err.response?.data;
  if (!data) return "Cannot connect to server. Is Django running?";
  if (data.detail) return data.detail;
  return Object.entries(data)
    .map(([field, msg]) => `${field}: ${Array.isArray(msg) ? msg.join(" ") : msg}`)
    .join(" | ");
}