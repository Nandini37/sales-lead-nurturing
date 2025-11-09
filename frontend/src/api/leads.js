import apiClient from './client';

export const leadsAPI = {
  shortlist: async (filters) => {
    const response = await apiClient.post('/leads/shortlist', filters);
    return response.data;
  },

  list: async (limit = 50, offset = 0) => {
    const response = await apiClient.get('/leads/', {
      params: { limit, offset },
    });
    return response.data;
  },

  get: async (id) => {
    const response = await apiClient.get(`/leads/${id}`);
    return response.data;
  },
};

