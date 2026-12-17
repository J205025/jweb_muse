import axios from 'axios';

export default defineNuxtPlugin((nuxtApp) => {
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase;

  // Create axios instance
  const api = axios.create({
    baseURL: apiBase,
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Request interceptor: add auth token
  api.interceptors.request.use((config) => {
    if (process.client) {
      const token = localStorage.getItem('authToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  });

  // Response interceptor: handle errors
  api.interceptors.response.use(
    (response) => response,
    (error) => {
      if (process.client && error.response && error.response.status === 401) {
        // Always remove token on 401
        localStorage.removeItem('authToken');
        
        const publicRoutes = ['/', '/login', '/register'];
        const currentPath = window.location.pathname;
        
        if (!publicRoutes.includes(currentPath)) {
          console.log('Session expired or unauthorized. Redirecting to login...');
          navigateTo('/login');
        }
      }
      return Promise.reject(error);
    }
  );

  // Provide the axios instance globally as $axios
  return {
    provide: {
      axios: api
    }
  };
});
