export default defineNuxtPlugin((nuxtApp) => {
  // Handle 401 Unauthorized globally
  const handle401 = () => {
    // Always remove token on 401
    localStorage.removeItem('authToken');
    
    const publicRoutes = ['/', '/login', '/register'];
    const currentPath = window.location.pathname;
    
    if (!publicRoutes.includes(currentPath)) {
      console.log('Session expired or unauthorized. Redirecting to login...');
      navigateTo('/login');
    }
  };

  // Intercept native fetch
  const { fetch: originalFetch } = window;
  window.fetch = async (...args) => {
    const response = await originalFetch(...args);
    if (response.status === 401) {
      handle401();
    }
    return response;
  };
});
