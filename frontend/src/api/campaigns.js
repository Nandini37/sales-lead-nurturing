import apiClient from './client';

export const campaignsAPI = {
  list: async () => {
    const response = await apiClient.get('/campaigns/');
    return response.data;
  },

  get: async (id) => {
    const response = await apiClient.get(`/campaigns/${id}`);
    return response.data;
  },

  create: async (campaignData) => {
    const response = await apiClient.post('/campaigns/', campaignData);
    return response.data;
  },

  update: async (id, campaignData) => {
    const response = await apiClient.put(`/campaigns/${id}`, campaignData);
    return response.data;
  },

  delete: async (id) => {
    const response = await apiClient.delete(`/campaigns/${id}`);
    return response.data;
  },

  addLeads: async (id, leadIds) => {
    const response = await apiClient.post(`/campaigns/${id}/add-leads`, {
      lead_ids: leadIds,
    });
    return response.data;
  },

  execute: async (id) => {
    const response = await apiClient.post(`/campaigns/${id}/execute`);
    return response.data;
  },

  sendMessages: async (id) => {
    const response = await apiClient.post(`/campaigns/${id}/send-messages`);
    return response.data;
  },

  getMetrics: async (id) => {
    const response = await apiClient.get(`/campaigns/${id}/metrics`);
    return response.data;
  },

  getConversations: async (id) => {
    // This endpoint might need to be added to backend
    const response = await apiClient.get(`/campaigns/${id}/conversations`);
    return response.data;
  },
};

