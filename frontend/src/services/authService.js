import api from "./api";

export function register(email, password) {
  return api.post("/api/v1/auth/register", { email, password });
}

export function login(email, password) {
  return api.post("/api/v1/auth/login", { email, password });
}