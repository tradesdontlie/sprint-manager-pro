// API Client for Sprint Manager Pro

const API_BASE_URL = 'http://localhost:8000/api/v1';

// Helper function for API calls
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.detail || `HTTP error! status: ${response.status}`);
        }

        // Handle 204 No Content
        if (response.status === 204) {
            return null;
        }

        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Projects API
const projectsAPI = {
    list: () => apiCall('/projects'),
    create: (data) => apiCall('/projects', { method: 'POST', body: JSON.stringify(data) }),
    get: (id) => apiCall(`/projects/${id}`),
    update: (id, data) => apiCall(`/projects/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
    delete: (id) => apiCall(`/projects/${id}`, { method: 'DELETE' }),
    stats: (id) => apiCall(`/projects/${id}/stats`),
};

// Sprints API
const sprintsAPI = {
    list: (params = {}) => {
        const query = new URLSearchParams(params).toString();
        return apiCall(`/sprints${query ? '?' + query : ''}`);
    },
    create: (data) => apiCall('/sprints', { method: 'POST', body: JSON.stringify(data) }),
    getCurrent: () => apiCall('/sprints/current'),
    get: (id) => apiCall(`/sprints/${id}`),
    update: (id, data) => apiCall(`/sprints/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
    delete: (id) => apiCall(`/sprints/${id}`, { method: 'DELETE' }),
    start: (id) => apiCall(`/sprints/${id}/start`, { method: 'POST' }),
    complete: (id) => apiCall(`/sprints/${id}/complete`, { method: 'POST' }),
    stats: (id) => apiCall(`/sprints/${id}/stats`),
};

// Tasks API
const tasksAPI = {
    list: (params = {}) => {
        const query = new URLSearchParams(params).toString();
        return apiCall(`/tasks${query ? '?' + query : ''}`);
    },
    create: (data) => apiCall('/tasks', { method: 'POST', body: JSON.stringify(data) }),
    get: (id) => apiCall(`/tasks/${id}`),
    update: (id, data) => apiCall(`/tasks/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
    delete: (id) => apiCall(`/tasks/${id}`, { method: 'DELETE' }),
    complete: (id) => apiCall(`/tasks/${id}/complete`, { method: 'POST' }),
    move: (id, sprintId) => apiCall(`/tasks/${id}/move`, {
        method: 'POST',
        body: JSON.stringify({ sprint_id: sprintId })
    }),
    getSubtasks: (id) => apiCall(`/tasks/${id}/subtasks`),
    batchCreate: (tasks) => apiCall('/tasks/batch', {
        method: 'POST',
        body: JSON.stringify({ tasks })
    }),
};

// Images API
const imagesAPI = {
    uploadTaskImages: async (taskId, files) => {
        const formData = new FormData();
        for (const file of files) {
            formData.append('files', file);
        }

        const response = await fetch(`${API_BASE_URL}/tasks/${taskId}/images`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }

        return await response.json();
    },

    uploadSprintImages: async (sprintId, files) => {
        const formData = new FormData();
        for (const file of files) {
            formData.append('files', file);
        }

        const response = await fetch(`${API_BASE_URL}/sprints/${sprintId}/images`, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }

        return await response.json();
    },

    listTaskImages: (taskId) => apiCall(`/tasks/${taskId}/images`),
    listSprintImages: (sprintId) => apiCall(`/sprints/${sprintId}/images`),
    getImageUrl: (imageId) => `${API_BASE_URL}/images/${imageId}`,
    getThumbnailUrl: (imageId) => `${API_BASE_URL}/images/${imageId}/thumbnail`,
    delete: (imageId) => apiCall(`/images/${imageId}`, { method: 'DELETE' }),
};

// Analytics API
const analyticsAPI = {
    overall: () => apiCall('/stats'),
    velocity: () => apiCall('/stats/velocity'),
    burndown: () => apiCall('/stats/burndown'),
    tags: () => apiCall('/stats/tags'),
};
