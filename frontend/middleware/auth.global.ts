export default defineNuxtRouteMiddleware((to, from) => {
  // List of public routes that don't require authentication
  const publicRoutes = ['/', '/login', '/register']
  
  // Check if the current route is public
  const isPublicRoute = publicRoutes.includes(to.path)
  
  // Only run on the client side where localStorage is available
  if (process.client) {
    const token = localStorage.getItem('authToken')
    
    // If it's a private route and no token is found, redirect to login
    if (!isPublicRoute && !token) {
      console.log('No auth token found, redirecting to login...')
      return navigateTo('/login')
    }
  }
})
