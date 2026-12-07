const API_BASE_URL = process.env.VUE_APP_API_BASE_URL || "/api";

async function request(endpoint, options = {}, token = "") {
  const headers = { ...(options.headers || {}) };
  if (options.body) headers["Content-Type"] = "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const error = new Error(
      data.error || `HTTP error! status: ${response.status}`
    );
    error.status = response.status;
    throw error;
  }
  return data;
}

export const apiService = {
  get(endpoint, token = "") {
    return request(endpoint, { method: "GET" }, token);
  },
  post(endpoint, payload, token = "") {
    return request(
      endpoint,
      { method: "POST", body: JSON.stringify(payload) },
      token
    );
  },
  delete(endpoint, token = "") {
    return request(endpoint, { method: "DELETE" }, token);
  },
};
