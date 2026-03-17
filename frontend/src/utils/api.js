import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({ baseURL: BASE, timeout: 60_000 })

export const sendChat = (message, sessionId, language = null) =>
  api.post('/api/chat', {
    message,
    session_id: sessionId,
    language,
    response_in_original_language: true,
  })

export const submitFeedback = (sessionId, messageIndex, rating, comment = '') =>
  api.post('/api/feedback', {
    session_id: sessionId,
    message_index: messageIndex,
    rating,
    comment,
  })

export const checkHealth = () => api.get('/api/health')

// ── Admin ──────────────────────────────────────────────────────────────────
const adminHeaders = (key) => ({ 'x-admin-key': key })

export const adminScrape = (key, forceRefresh = false) =>
  api.post('/api/admin/scrape', { secret_key: key, force_refresh: forceRefresh }, {
    headers: adminHeaders(key),
  })

export const adminStats = (key) =>
  api.get('/api/admin/stats', { headers: adminHeaders(key) })

export const adminQueries = (key, limit = 50) =>
  api.get(`/api/admin/queries?limit=${limit}`, { headers: adminHeaders(key) })

export const adminKB = (key) =>
  api.get('/api/admin/kb', { headers: adminHeaders(key) })

export const adminClearKB = (key) =>
  api.delete('/api/admin/kb', { headers: adminHeaders(key) })
