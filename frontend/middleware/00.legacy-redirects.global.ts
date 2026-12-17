const LEGACY_REDIRECTS: Record<string, string> = {
  '/pcplayer': '/player/pcplayer',
  '/pc_playlist': '/player/pc_playlist',
  '/piplayer': '/player/piplayer',
  '/pi_playlist': '/player/pi_playlist',
  '/notetravel': '/cycling/notetravel',
  '/notelearning': '/notebooks/notelearning',
  '/learningwebsites': '/notebooks/learningwebsites'
}

export default defineNuxtRouteMiddleware((to) => {
  const normalizedPath = to.path.length > 1 ? to.path.replace(/\/+$/, '') : to.path

  if (LEGACY_REDIRECTS[normalizedPath]) {
    return navigateTo(
      { path: LEGACY_REDIRECTS[normalizedPath], query: to.query, hash: to.hash },
      { replace: true }
    )
  }

  if (normalizedPath.startsWith('/podcast/')) {
    return navigateTo(
      { path: `/english${normalizedPath}`, query: to.query, hash: to.hash },
      { replace: true }
    )
  }
})
