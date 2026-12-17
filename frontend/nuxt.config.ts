// nuxt.config.ts
export default defineNuxtConfig({
  // 1. ADD THIS LINE to fix the warning
  compatibilityDate: '2026-05-15',

  // Enable SPA mode for client-side routing
  ssr: false,

  // Configure for static generation
  nitro: {
    preset: 'static',
    prerender: {
      routes: [
        '/english/vocabulary_user',
        '/english/vocabulary_TOEFL',
        '/english/vocabulary_GRE',
        '/english/vocabulary_SAT',
        '/english/vocabulary_TOEIC',
        '/english/vocabulary_LIFE'
      ]
    }
  },

  // Vite optimization to prevent page reloads during development
  vite: {
    optimizeDeps: {
      include: [
        '@vue/devtools-core',
        '@vue/devtools-kit',
        'axios'
      ]
    }
  },

  // Disable payload extraction for SPA mode
  experimental: {
    viteEnvironmentApi: true,
    payloadExtraction: false
  },

  // Configure the app for SPA deployment
  app: {
    head: {
      title: 'My Media Player',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' }
      ],
      link: [
        { rel: 'stylesheet', href: 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css' }
      ]
    }
  },

  // CSS framework
  css: ['~/assets/css/tailwind.css'],

  // Modules
  modules: ['@nuxtjs/tailwindcss', '@nuxt/image'],

  // Development server configuration
  devtools: { enabled: true },

  // Runtime configuration
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || (
        process.env.NODE_ENV === 'production' ? '' : 'http://192.168.2.101:8000'
      )
    }
  }
})
