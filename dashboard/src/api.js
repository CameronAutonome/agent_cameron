// Support both VITE_ prefix and raw API_BASE_URL for flexibility
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || import.meta.env.API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    const message = payload?.detail || `Request failed: ${response.status}`;
    throw new Error(message);
  }

  // Handle plain text responses (like artifacts)
  const contentType = response.headers.get("content-type");
  if (contentType && contentType.includes("text/plain")) {
    return response.text();
  }

  return response.json();
}

export const api = {
  baseUrl: API_BASE_URL,
  
  // Agents
  getAgents: () => request("/api/agents"),
  getAgent: (id) => request(`/api/agents/${id}`),
  updateAgent: (id, content) => request(`/api/agents/${id}`, {
    method: "PUT",
    body: JSON.stringify({ content }),
  }),

  // Runs
  getRuns: () => request("/api/runs"),
  getRun: (id) => request(`/api/runs/${id}`),
  createMission: (payload) => request("/api/missions", {
    method: "POST",
    body: JSON.stringify(payload),
  }),
  deleteRun: (id) => request(`/api/runs/${id}`, { method: "DELETE" }),
  approveRun: (id) => request(`/api/runs/${id}/approve`, { method: "POST" }),

  // Artifacts
  getArtifact: (runId, name) => request(`/api/runs/${runId}/artifacts/${name}`),
};
