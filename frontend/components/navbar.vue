<template>
  <nav class="bg-gray-800 p-4 shadow-lg">
    <div class="container mx-auto flex justify-between items-center">
      <NuxtLink :to="'/'" class="text-white text-2xl font-bold">
        My Media Player
      </NuxtLink>
      
      <div class="hidden md:flex items-center space-x-6 flex-1 ml-8">
        
        <div class="relative">
          <button @click="toggleMediaDropdown" class="text-gray-300 hover:text-white transition duration-300 flex items-center">
            媒體播放
            <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
          </button>
          <div v-if="isMediaDropdownOpen" @mouseleave="closeDropdowns" class="absolute left-0 mt-2 w-48 rounded-md shadow-lg bg-gray-700 z-10">
            <NuxtLink :to="isLoggedIn ? '/player/pcplayer' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">電腦播放</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/player/piplayer' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">音響播放</NuxtLink>
          </div>
        </div>



        <div class="relative">
          <button @click="toggleTwStockInfoDropdown" class="text-gray-300 hover:text-white transition duration-300 flex items-center">
            台股資訊
            <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
          </button>
          <div v-if="isTwStockInfoDropdownOpen" @mouseleave="closeDropdowns" class="absolute left-0 mt-2 w-48 rounded-md shadow-lg bg-gray-700 z-10">
            <NuxtLink :to="isLoggedIn ? '/twstock/twstockcalendar' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">交易行事曆</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/twstock/twstockfavlist' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">我的個股</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/twstock/twstockgruplist1' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">類股清單</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/twstock/twstocklist_trrate' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">交易排行</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/twstock/twstockpredicta' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">台股選股</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/twstock/twstockmemo1' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">財經摘要</NuxtLink>
          </div>
        </div>

        
        <div class="relative">
          <button @click="toggleEnglishDropdown" class="text-gray-300 hover:text-white transition duration-300 flex items-center">
            英文學習
            <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
          </button>
          <div v-if="isEnglishDropdownOpen" @mouseleave="closeDropdowns" class="absolute left-0 mt-2 w-48 rounded-md shadow-lg bg-gray-700 z-10">
            <NuxtLink :to="isLoggedIn ? '/english/vocabulary_user' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">每日單字</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/english/Lyrics_Daily' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">閱讀聽力</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/english/podcast/https%3A%2F%2Ffeeds.simplecast.com%2F54nAGcIl' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">最新播客</NuxtLink>
          </div>
        </div>

        <div class="relative">
          <button @click="toggleCycleDropdown" class="text-gray-300 hover:text-white transition duration-300 flex items-center">
            單車資訊
            <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
          </button>
          <div v-if="isCycleDropdownOpen" @mouseleave="closeDropdowns" class="absolute left-0 mt-2 w-48 rounded-md shadow-lg bg-gray-700 z-10">
            <NuxtLink :to="isLoggedIn ? '/cycling/cycleroute' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">單車路線</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/cycling/cyclingwebsite' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">單車網站</NuxtLink>
            <NuxtLink :to="isLoggedIn ? '/cycling/notetravel' : '/'" class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300" @click="closeDropdowns">旅遊筆記</NuxtLink>
          </div>
        </div>

        <div class="relative">
          <button @click="toggleNoteDropdown" class="text-gray-300 hover:text-white transition duration-300 flex items-center">
            個人記事
            <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
          </button>
          <div v-if="isNoteDropdownOpen" @mouseleave="closeDropdowns" class="absolute left-0 mt-2 w-48 rounded-md shadow-lg bg-gray-700 z-10">
            <NuxtLink
              :to="isLoggedIn ? '/notebooks/notelearning' : '/'"
              class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300"
              @click="closeDropdowns"
            >
              學習筆記
            </NuxtLink>
            <NuxtLink
              :to="isLoggedIn ? '/notebooks/learningwebsites' : '/'"
              class="block px-4 py-2 text-gray-300 hover:bg-gray-600 hover:text-white transition duration-300"
              @click="closeDropdowns"
            >
              學習網站
            </NuxtLink>
          </div>
        </div>

        <div class="flex-grow"></div>
        <div class="text-gray-300 font-mono hidden lg:block">{{ dateTimeString }}</div>

        <template v-if="isLoggedIn">
          <NuxtLink to="/userinfo" class="text-gray-300 hover:text-white transition duration-300">Hi, {{ currentUser.toUpperCase() }}</NuxtLink>
          <button @click="handleLogout" class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded ml-4">
            登出
          </button>
        </template>
      </div>
      
      <button @click="toggleMobileMenu" class="md:hidden text-white">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16m-7 6h7" />
        </svg>
      </button>
    </div>
    
    <div :class="{ 'hidden': !isMobileMenuOpen }" class="md:hidden mt-4">
      <div class="block text-gray-300 py-2 px-4 font-mono">{{ dateTimeString }}</div>
      <div class="px-4 py-1 text-gray-500 text-xs font-semibold">媒體播放</div>
      <NuxtLink :to="isLoggedIn ? '/player/pcplayer' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">電腦播放</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/player/piplayer' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">音響播放</NuxtLink>
      <div class="px-4 py-1 text-gray-500 text-xs font-semibold">台股資訊</div>
      <NuxtLink :to="isLoggedIn ? '/twstock/twstockcalendar' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">交易行事曆</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/twstock/twstockfavlist' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">我的個股</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/twstock/twstockgruplist1' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">類股清單</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/twstock/twstocklist_trrate' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">交易排行</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/twstock/twstockpredicta' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">台股選股</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/twstock/twstockmemo1' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">財經摘要</NuxtLink>
      <div class="px-4 py-1 text-gray-500 text-xs font-semibold">英文學習</div>
      <NuxtLink :to="isLoggedIn ? '/english/vocabulary_user' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">每日單字</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/english/Lyrics_Daily' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">閱讀聽力</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/english/podcast/https%3A%2F%2Ffeeds.simplecast.com%2F54nAGcIl' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">最新播客</NuxtLink>
      <div class="px-4 py-1 text-gray-500 text-xs font-semibold">單車資訊</div>
      <NuxtLink :to="isLoggedIn ? '/cycling/cycleroute' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">單車路線</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/cycling/cyclingwebsite' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">單車網站</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/cycling/notetravel' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">旅遊筆記</NuxtLink>
      <div class="px-4 py-1 text-gray-500 text-xs font-semibold">個人記事</div>
      <NuxtLink :to="isLoggedIn ? '/notebooks/notelearning' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">學習筆記</NuxtLink>
      <NuxtLink :to="isLoggedIn ? '/notebooks/learningwebsites' : '/'" class="block text-gray-300 hover:text-white py-2 px-6" @click="toggleMobileMenu">學習網站</NuxtLink>
      <template v-if="isLoggedIn">
        <NuxtLink to="/userinfo" class="block text-gray-300 hover:text-white py-2 px-4">Welcome, {{ currentUser.toUpperCase() }}</NuxtLink>
        <button @click="handleLogout" class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded">
          登出
        </button>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

// Get runtime config
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

// Mobile menu state
const isMobileMenuOpen = ref(false);
// New state for dropdowns
const isMediaDropdownOpen = ref(false);
const isTwStockInfoDropdownOpen = ref(false);
const isEnglishDropdownOpen = ref(false);
const isCycleDropdownOpen = ref(false);
const isNoteDropdownOpen = ref(false);

// Authentication state
const isLoggedIn = useState('isLoggedIn', () => false);
const authChecked = useState('authChecked', () => false);
const currentUser = useState('currentUser', () => '');
const hasSharedLearningNotes = useState('hasSharedLearningNotes', () => false);
const hasSharedTravelNotes = useState('hasSharedTravelNotes', () => false);
const hasSharedWebsites = useState('hasSharedWebsites', () => false);

// Date and Time state
const dateTimeString = ref('');
let timer;

const updateTime = () => {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  dateTimeString.value = `${month}/${day} ${hours}:${minutes}`;
};

const toggleMobileMenu = () => {
  isMobileMenuOpen.value = !isMobileMenuOpen.value;
};

// New functions to toggle dropdowns
const closeDropdowns = () => {
  isMediaDropdownOpen.value = false;
  isTwStockInfoDropdownOpen.value = false;
  isEnglishDropdownOpen.value = false;
  isCycleDropdownOpen.value = false;
  isNoteDropdownOpen.value = false;
};

const toggleMediaDropdown = () => {
  isMediaDropdownOpen.value = !isMediaDropdownOpen.value;
  isTwStockInfoDropdownOpen.value = false;
  isEnglishDropdownOpen.value = false;
  isCycleDropdownOpen.value = false;
  isNoteDropdownOpen.value = false;
};

const toggleTwStockInfoDropdown = () => {
  isTwStockInfoDropdownOpen.value = !isTwStockInfoDropdownOpen.value;
  isMediaDropdownOpen.value = false;
  isEnglishDropdownOpen.value = false;
  isCycleDropdownOpen.value = false;
  isNoteDropdownOpen.value = false;
};

const toggleEnglishDropdown = () => {
  isEnglishDropdownOpen.value = !isEnglishDropdownOpen.value;
  isMediaDropdownOpen.value = false;
  isTwStockInfoDropdownOpen.value = false;
  isCycleDropdownOpen.value = false;
  isNoteDropdownOpen.value = false;
};

const toggleCycleDropdown = () => {
  isCycleDropdownOpen.value = !isCycleDropdownOpen.value;
  isMediaDropdownOpen.value = false;
  isTwStockInfoDropdownOpen.value = false;
  isEnglishDropdownOpen.value = false;
  isNoteDropdownOpen.value = false;
};

const toggleNoteDropdown = () => {
  isNoteDropdownOpen.value = !isNoteDropdownOpen.value;
  isMediaDropdownOpen.value = false;
  isTwStockInfoDropdownOpen.value = false;
  isEnglishDropdownOpen.value = false;
  isCycleDropdownOpen.value = false;
};

// Check authentication status
const checkAuthStatus = async () => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      isLoggedIn.value = false;
      return;
    }

    const { $axios } = useNuxtApp();
    const response = await $axios.get('/users/me/');

    isLoggedIn.value = true;
    currentUser.value = response.data.username;

    try {
      const [shareRes, webShareRes] = await Promise.all([
        $axios.get('/users/me/note_shares'),
        $axios.get('/users/me/website_shares')
      ]);
      const sharedNotes = Array.isArray(shareRes.data?.shared_with_me) ? shareRes.data.shared_with_me : [];
      hasSharedLearningNotes.value = sharedNotes.some(s => (s.note_type || 'learning') === 'learning');
      hasSharedTravelNotes.value = sharedNotes.some(s => s.note_type === 'travel');
      hasSharedWebsites.value = Array.isArray(webShareRes.data?.shared_with_me) && webShareRes.data.shared_with_me.length > 0;
    } catch (shareErr) {
      console.error('Failed to fetch shares:', shareErr);
      hasSharedLearningNotes.value = false;
      hasSharedTravelNotes.value = false;
      hasSharedWebsites.value = false;
    }
  } catch (error) {
    console.error('Auth check error:', error);
    isLoggedIn.value = false;
    currentUser.value = '';
    hasSharedLearningNotes.value = false;
    hasSharedTravelNotes.value = false;
    hasSharedWebsites.value = false;
    // The axios interceptor will handle 401 redirect if needed
  } finally {
    authChecked.value = true;
  }
};

// Handle logout
const handleLogout = () => {
  localStorage.removeItem('authToken');
  isLoggedIn.value = false;
  currentUser.value = '';
  hasSharedLearningNotes.value = false;
  hasSharedTravelNotes.value = false;
  hasSharedWebsites.value = false;
  // Use Nuxt's navigateTo for proper SPA navigation
  navigateTo('/');
};

// Check auth status when component mounts
onMounted(() => {
  checkAuthStatus();
  updateTime();
  timer = setInterval(updateTime, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>