import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const projectsApi = {
  create: () => api.post('/api/projects/'),
  list: () => api.get('/api/projects/'),
  get: (id) => api.get(`/api/projects/${id}`),
  update: (id, data) => api.put(`/api/projects/${id}`, data),
  delete: (id) => api.delete(`/api/projects/${id}`),
  setConcept: (id, concept) => api.post(`/api/projects/${id}/concept`, concept),
  toggleTTS: (id) => api.post(`/api/projects/${id}/tts/toggle`),
};

export const worldbuildingApi = {
  generateQuestions: (projectId, concept, count = 50) =>
    api.post(`/api/worldbuilding/${projectId}/questions`, { concept, count }),
  submitAnswer: (projectId, questionId, answerText) =>
    api.post(`/api/worldbuilding/${projectId}/answer`, { question_id: questionId, answer_text: answerText }),
  skipQuestion: (projectId, questionId) =>
    api.post(`/api/worldbuilding/${projectId}/skip/${questionId}`),
  pruneEntity: (projectId, entityName) =>
    api.post(`/api/worldbuilding/${projectId}/prune`, { entity_name: entityName }),
  generateSourceOfTruth: (projectId) =>
    api.post(`/api/worldbuilding/${projectId}/generate-source-of-truth`),
  getQuestions: (projectId, status = null) => {
    const params = status ? { status } : {};
    return api.get(`/api/worldbuilding/${projectId}/questions`, { params });
  },
};

export const draftingApi = {
  createChapter: (projectId, chapterNumber, events) =>
    api.post(`/api/drafting/${projectId}/chapter`, { chapter_number: chapterNumber, events }),
  refineChapter: (projectId, chapterNumber, refinement) =>
    api.post(`/api/drafting/${projectId}/refine`, { chapter_number: chapterNumber, refinement }),
  getChapter: (projectId, chapterNumber) =>
    api.get(`/api/drafting/${projectId}/chapter/${chapterNumber}`),
  listChapters: (projectId) =>
    api.get(`/api/drafting/${projectId}/chapters`),
  markComplete: (projectId, chapterNumber) =>
    api.post(`/api/drafting/${projectId}/chapter/${chapterNumber}/complete`),
  getRefinementQuestions: (projectId, chapterNumber) =>
    api.post(`/api/drafting/${projectId}/chapter/${chapterNumber}/questions`),
};

export default api;
