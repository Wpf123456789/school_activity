import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export const activityApi = {
  list: (params?: { skip?: number; limit?: number; status_filter?: string }) =>
    api.get('/activities/', { params }),

  get: (id: number) => api.get(`/activities/${id}`),

  create: (data: any) => api.post('/activities/', data),

  update: (id: number, data: any) => api.put(`/activities/${id}`, data),

  delete: (id: number) => api.delete(`/activities/${id}`),
}

export const workflowApi = {
  execute: (activityId: number) =>
    api.post(`/workflow/execute?activity_id=${activityId}`),

  executePhase: (activityId: number, phase: string) =>
    api.post(`/workflow/execute-phase?activity_id=${activityId}&phase=${phase}`),

  getStatus: (activityId: number) =>
    api.get(`/workflow/status/${activityId}`),

  syncTasks: (activityId: number) =>
    api.post(`/workflow/tasks/sync?activity_id=${activityId}`),

  syncRisks: (activityId: number) =>
    api.post(`/workflow/risks/sync?activity_id=${activityId}`),
}

export const agentApi = {
  list: () => api.get('/agents/'),

  get: (agentType: string) => api.get(`/agents/${agentType}`),
}

export default api
