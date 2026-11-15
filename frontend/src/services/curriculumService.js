import api from './api'

export function getCurriculum() {
  return api.get('/api/v1/curriculum')
}

export function getCurriculumTechnique(techniqueId) {
  return api.get(`/api/v1/curriculum/techniques/${encodeURIComponent(techniqueId)}`)
}
