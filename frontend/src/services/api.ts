import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("medvision_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && !["/login", "/register"].includes(window.location.pathname)) {
      localStorage.removeItem("medvision_token");
      localStorage.removeItem("medvision_user");
      window.location.assign("/login");
    }
    return Promise.reject(error);
  },
);

export default api;
