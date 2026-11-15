import api from './api'

export function getProgress() {
  return api.get('/api/v1/progress')
}

export function getProfile() {
  return api.get('/api/v1/profile')
}

export function updateProfile(profile) {
  return api.put('/api/v1/profile', profile)
}

export function completeLesson(techniqueId) {
  return api.post(`/api/v1/curriculum/techniques/${encodeURIComponent(techniqueId)}/complete`)
}

export function getDailyChallenge() {
  return api.get('/api/v1/daily-challenge')
}
