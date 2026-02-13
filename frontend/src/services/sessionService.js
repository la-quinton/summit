import api from "./api";

export function createSession(config) {
  return api.post("/api/v1/sessions", {
    duration: config.duration,
    techniques: config.techniques,
  });
}

export function getNextProblem(sessionId) {
  return api.get(`/api/v1/sessions/${sessionId}/next_problem`);
}

export function submitAnswer(sessionId, answer) {
  return api.post("/api/v1/sessions/answer", {
    session_id: sessionId,
    answer: answer,
  });
}

export function getSession(sessionId) {
  return api.get(`/api/v1/sessions/${sessionId}`);
}

export function getStats() {
  return api.get("/api/v1/stats")
}

export async function getTechniques() {
  const data = await api.get("/api/v1/techniques");
  return data.techniques;
}