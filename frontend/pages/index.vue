<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal">

    <navbar />

    <main class="container mx-auto mt-10 mb-10 p-6 min-h-screen">
      <div class="bg-white p-8 rounded-lg shadow-xl text-center">
        <h1 class="text-5xl font-extrabold text-gray-900 mb-4">My Media Player Website! 🚀</h1>
        <p class="text-gray-600 text-lg mb-6">
          This is my personal media player station. 
        </p>
        <template v-if="authChecked && !isLoggedIn">
          <a href="login" class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-full">
            Log in
          </a>
        </template>
      </div>
    <div class="wallpaper">
      <img v-if="wallpaperSrc" :src="wallpaperSrc" alt="Wallpaper" class="w-full max-h-[80vh] mt-10 rounded-lg shadow-lg">
      <div v-else class="w-full h-[60vh] mt-10 rounded-lg bg-gray-200 animate-pulse"></div>
    </div>
    </main>

    
    <footer />

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const isLoggedIn = useState('isLoggedIn', () => false);
const authChecked = useState('authChecked', () => false);
const wallpaperSrc = ref('');
const apiBase = useRuntimeConfig().public.apiBase;

useHead({ title: '首頁' });

onMounted(async () => {
  // Authentication status is handled by the navbar component using shared state
  
  try {
    const response = await fetch(`${apiBase}/api/wallpaper-images`);
    const images = await response.json();
    if (images.length > 0) {
      const randomIndex = Math.floor(Math.random() * images.length);
      wallpaperSrc.value = images[randomIndex];
    }
  } catch (error) {
    console.error('Error fetching wallpaper images:', error);
    // Fallback to a default image in case of an error
    wallpaperSrc.value = '/images/home_picture/01.jpg';
  }
});
</script>

<style scoped>
/* Scoped styles can be added here if needed */
</style>
