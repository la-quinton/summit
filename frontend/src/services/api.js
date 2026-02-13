import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
    timeout: 8000,
    headers: {
        "Content-Type": "application/json"
    }
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token && token !== "undefined") {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
    response => response.data,
    error => {
        console.error("API Error", error.response?.data || error.message);
        return Promise.reject(error);
    }
);

export default api;