import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("devbridge_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authAPI = {
  register: (data) => api.post("/api/auth/register", data),
  login: (data) => api.post("/api/auth/login", data),
  githubUrl: () => api.get("/api/auth/github/url"),
  githubCallback: (code) => api.post("/api/auth/github/callback", { code }),
};

export const userAPI = {
  getMe: () => api.get("/api/users/me"),
  updateMe: (data) => api.put("/api/users/me", data),
};

export const projectsAPI = {
  search: (params) => api.get("/api/projects/search", { params }),
  recommended: () => api.get("/api/projects/recommended"),
  details: (owner, repo) => api.get(`/api/projects/${owner}/${repo}`),
  getSaved: () => api.get("/api/projects/saved"),
  save: (data) => api.post("/api/projects/saved", data),
  removeSaved: (repoId) => api.delete(`/api/projects/saved/${repoId}`),
};

export const issuesAPI = {
  search: (params) => api.get("/api/issues/search", { params }),
  getBookmarks: () => api.get("/api/issues/bookmarks"),
  bookmark: (data) => api.post("/api/issues/bookmarks", data),
  removeBookmark: (issueId) => api.delete(`/api/issues/bookmarks/${issueId}`),
};

export const roadmapAPI = {
  getLessons: () => api.get("/api/roadmap/lessons"),
  getProgress: () => api.get("/api/roadmap/progress"),
  toggleLesson: (lessonId, completed) =>
    api.post("/api/roadmap/progress", { lesson_id: lessonId, completed }),
};

export const mentorsAPI = {
  list: (params) => api.get("/api/mentors", { params }),
  upsertProfile: (data) => api.post("/api/mentors/profile", data),
  getMyRequests: () => api.get("/api/mentors/requests/me"),
  sendRequest: (data) => api.post("/api/mentors/requests", data),
  respondRequest: (requestId, status) =>
    api.patch(`/api/mentors/requests/${requestId}`, { status }),
};

export const dashboardAPI = {
  getSummary: () => api.get("/api/dashboard"),
};

export default api;
