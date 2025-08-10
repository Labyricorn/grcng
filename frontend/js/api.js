// API base configuration
const API_BASE_URL = 'http://localhost:8000/api';

// Axios instance with default config
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json'
    }
});

// Add token to requests if available
api.interceptors.request.use(config => {
    const token = localStorage.getItem('access_token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// API service object
const apiService = {
    // Auth endpoints
    login: async (username, password) => {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);
        const response = await api.post('/token', formData);
        return response.data;
    },

    // Systems endpoints
    getSystems: async () => {
        const response = await api.get('/systems');
        return response.data;
    },
    
    createSystem: async (systemData) => {
        const response = await api.post('/systems', systemData);
        return response.data;
    },

    updateSystem: async (id, systemData) => {
        const response = await api.put(`/systems/${id}`, systemData);
        return response.data;
    },

    deleteSystem: async (id) => {
        const response = await api.delete(`/systems/${id}`);
        return response.data;
    },

    // POA&M endpoints
    getPOAMs: async (systemId = null) => {
        const url = systemId ? `/poams?system_id=${systemId}` : '/poams';
        const response = await api.get(url);
        return response.data;
    },

    createPOAM: async (poamData) => {
        const response = await api.post('/poams', poamData);
        return response.data;
    },

    updatePOAM: async (id, poamData) => {
        const response = await api.put(`/poams/${id}`, poamData);
        return response.data;
    },

    deletePOAM: async (id) => {
        const response = await api.delete(`/poams/${id}`);
        return response.data;
    },

    // Document endpoints
    uploadDocument: async (formData) => {
        const response = await api.post('/documents', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
        return response.data;
    },

    getDocuments: async (systemId = null, poamId = null) => {
        let url = '/documents';
        if (systemId) url += `?system_id=${systemId}`;
        if (poamId) url += `${systemId ? '&' : '?'}poam_id=${poamId}`;
        const response = await api.get(url);
        return response.data;
    },

    deleteDocument: async (id) => {
        const response = await api.delete(`/documents/${id}`);
        return response.data;
    },

    // Monitoring tasks endpoints
    getMonitoringTasks: async () => {
        const response = await api.get('/monitoring-tasks');
        return response.data;
    },

    createMonitoringTask: async (taskData) => {
        const response = await api.post('/monitoring-tasks', taskData);
        return response.data;
    },

    completeMonitoringTask: async (id) => {
        const response = await api.put(`/monitoring-tasks/${id}/complete`);
        return response.data;
    },

    deleteMonitoringTask: async (id) => {
        const response = await api.delete(`/monitoring-tasks/${id}`);
        return response.data;
    }
};
