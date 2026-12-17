<template>
  <div>
    <!-- Notification -->
    <div v-if="notification.message" :class="['fixed top-20 left-1/2 -translate-x-1/2 p-4 rounded-lg shadow-md z-50', notification.type === 'success' ? 'bg-green-500 text-white' : 'bg-red-500 text-white']">
      {{ notification.message }}
    </div>

    <!-- Pc Player Controls -->
    <div class="mt-4">
      <div class="flex items-center space-x-3">
        <button @click="togglepcPlay" :class="[isPcPlaying ? 'bg-green-500 hover:bg-green-700' : 'bg-gray-500 hover:bg-gray-700', 'text-white font-bold py-2 px-4 rounded whitespace-nowrap flex-shrink-0']">
          電腦播放
          <i :class="['fas', isPcPlaying ? 'fa-pause' : 'fa-play']"></i>
        </button>
        <span class="text-sm text-gray-500 dark:text-gray-400 whitespace-nowrap">{{ formatTime(pcCurrentTime) }}</span>
        <input type="range" min="0" :max="pcDuration" v-model="pcCurrentTime" class="flex-1" @input="seekpc">
        <span class="text-sm text-gray-500 dark:text-gray-400 whitespace-nowrap">{{ formatTime(pcDuration) }}</span>
        <div class="flex items-center space-x-2 ml-4">
          <i class="fas fa-volume-up text-gray-500 dark:text-gray-400"></i>
          <input type="range" min="0" max="1" step="0.01" v-model="pcVolume" @input="setpcVolume" class="w-24">
        </div>
      </div>
    </div>

    <!-- Pi Player Controls -->
    <div class="mt-4">
      <div class="flex items-center space-x-3">
        <button @click="togglePiPlay" :class="[isPiPlaying ? 'bg-blue-500 hover:bg-blue-700' : 'bg-gray-500 hover:bg-gray-700', 'text-white font-bold py-2 px-4 rounded whitespace-nowrap flex-shrink-0']">
          音響播放
          <i :class="['fas', isPiPlaying ? 'fa-pause' : 'fa-play']"></i>
        </button>
        <span class="text-sm text-gray-500 dark:text-gray-400 whitespace-nowrap">{{ formatTime(piCurrentTime) }}</span>
        <input type="range" min="0" :max="piDuration" v-model="piCurrentTime" class="flex-1" @input="seekPi">
        <span class="text-sm text-gray-500 dark:text-gray-400 whitespace-nowrap">{{ formatTime(piDuration) }}</span>
        <div class="flex items-center space-x-2 ml-4">
          <i class="fas fa-volume-up text-gray-500 dark:text-gray-400"></i>
          <input type="range" min="0" max="100" v-model="piVolume" @input="setPiVolume" class="w-24">
        </div>
      </div>
    </div>

    <audio ref="audioPlayer" :src="episode.audio_url" preload="none" class="hidden"></audio>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, defineProps, watch, computed, defineEmits } from 'vue';
import { useRuntimeConfig } from '#app';

const props = defineProps({
  episode: {
    type: Object,
    required: true,
  },
  playingInfo: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(['play']);

const config = useRuntimeConfig();
const audioPlayer = ref<HTMLAudioElement | null>(null);
const pcCurrentTime = ref(0);
const pcDuration = ref(0);
const pcVolume = ref(1);

const piCurrentTime = ref(0);
const piDuration = ref(0);
const piVolume = ref(80);

const isPcPlaying = computed(() => {
  return props.playingInfo.episodeId === props.episode.id && props.playingInfo.player === 'pc';
});

const isPiPlaying = computed(() => {
  return props.playingInfo.episodeId === props.episode.id && props.playingInfo.player === 'pi';
});

let mpdStatusInterval: any = null;

const formatTime = (seconds: number) => {
  const date = new Date(0);
  date.setSeconds(seconds || 0);
  return date.toISOString().substr(11, 8);
};

// Notification handling
const notification = ref({ message: '', type: 'success' });
const showNotification = (message: string, type: 'success' | 'error' = 'success', duration: number = 3000) => {
  notification.value = { message, type };
  setTimeout(() => {
    notification.value.message = '';
  }, duration);
};

// pc Player Logic
const togglepcPlay = () => {
  emit('play', props.episode.id, 'pc');
};

watch(() => props.playingInfo, (newInfo, oldInfo) => {
  const myId = props.episode.id;

  // --- PC Player Logic ---
  const wasPcPlaying = oldInfo.episodeId === myId && oldInfo.player === 'pc';
  const isNowPcPlaying = newInfo.episodeId === myId && newInfo.player === 'pc';

  if (audioPlayer.value) {
    if (isNowPcPlaying && !wasPcPlaying) {
      audioPlayer.value.play();
    } else if (wasPcPlaying && !isNowPcPlaying) {
      audioPlayer.value.pause();
    }
  }

  // --- Pi Player Logic ---
  const wasPiPlaying = oldInfo.episodeId === myId && oldInfo.player === 'pi';
  const isNowPiPlaying = newInfo.episodeId === myId && newInfo.player === 'pi';

  if (isNowPiPlaying && !wasPiPlaying) {
    // Start playing on Pi
    const authToken = localStorage.getItem('authToken');
    if (!authToken) {
      showNotification('You must be logged in to perform this action.', 'error');
      emit('play', props.episode.id, 'pi'); // Toggle back
      return;
    }
    fetch(`${config.public.apiBase}/pi_add_and_play_stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${authToken}` },
      body: JSON.stringify({ stream_url: props.episode.audio_url, title: props.episode.title, artist: 'Podcast' }),
    })
    .then(async response => {
      if (response.ok) {
        const result = await response.json();
        showNotification(result.message || 'Started playing on Pi.', 'success');
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to play on Pi.');
      }
    })
    .catch(error => {
      console.error('Error playing on Pi:', error);
      showNotification(error.message || 'An unexpected error occurred.', 'error');
      emit('play', props.episode.id, 'pi'); // Toggle back on error
    });
  } else if (wasPiPlaying && !isNowPiPlaying) {
    // Stop playing on Pi
    const authToken = localStorage.getItem('authToken');
    fetch(`${config.public.apiBase}/pi_pause`, { 
      method: 'POST',
      headers: { 'Authorization': `Bearer ${authToken}` }
    }).catch(error => {
      console.error('Error pausing Pi play:', error);
    });
  }
}, { deep: true });

const seekpc = (event: Event) => {
  const target = event.target as HTMLInputElement;
  if (audioPlayer.value) {
    audioPlayer.value.currentTime = parseFloat(target.value);
  }
};

const setpcVolume = (event: Event) => {
    const target = event.target as HTMLInputElement;
    if (audioPlayer.value) {
        audioPlayer.value.volume = parseFloat(target.value);
    }
};

const updatepcPlayerState = () => {
  if (audioPlayer.value) {
    pcCurrentTime.value = audioPlayer.value.currentTime;
    pcDuration.value = audioPlayer.value.duration;
    pcVolume.value = audioPlayer.value.volume;
  }
};

// Pi Player Logic
const togglePiPlay = () => {
  emit('play', props.episode.id, 'pi');
};

const seekPi = async (event: Event) => {
  const target = event.target as HTMLInputElement;
  const time = parseFloat(target.value);
  try {
    const authToken = localStorage.getItem('authToken');
    await fetch(`${config.public.apiBase}/pi_seekcur/${time}`, { 
      method: 'PUT',
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
  } catch (error) {
    console.error('Error seeking on Pi:', error);
  }
};

const setPiVolume = async (event: Event) => {
  const target = event.target as HTMLInputElement;
  const volume = parseInt(target.value, 10);
  try {
    const authToken = localStorage.getItem('authToken');
    await fetch(`${config.public.apiBase}/pi_setvol/${volume}`, { 
      method: 'PUT',
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
  } catch (error) {
    console.error('Error setting Pi volume:', error);
  }
};

const fetchMpdStatus = async () => {
  try {
    const authToken = localStorage.getItem('authToken');
    const response = await fetch(`${config.public.apiBase}/pi_mpd_status`, {
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    if (!response.ok) return;
    const status = await response.json();
    // Only update time/duration if it's the active episode
    if (isPiPlaying.value) {
        piCurrentTime.value = status.elapsed;
        piDuration.value = status.duration;
    } else {
        piCurrentTime.value = 0;
        piDuration.value = 0;
    }
    piVolume.value = status.volume;
  } catch (error) {
    // console.error('Error fetching MPD status:', error);
  }
};

onMounted(() => {
  if (audioPlayer.value) {
    audioPlayer.value.addEventListener('timeupdate', updatepcPlayerState);
    audioPlayer.value.addEventListener('loadedmetadata', updatepcPlayerState);
    audioPlayer.value.addEventListener('volumechange', updatepcPlayerState);
    
    // When audio playback ends naturally, inform parent to clear playing state
    audioPlayer.value.addEventListener('ended', () => {
        if(isPcPlaying.value) {
            emit('play', props.episode.id, 'pc');
        }
    });
  }
  
  mpdStatusInterval = setInterval(fetchMpdStatus, 1000);
});

onUnmounted(() => {
  if (audioPlayer.value) {
    audioPlayer.value.removeEventListener('timeupdate', updatepcPlayerState);
    audioPlayer.value.removeEventListener('loadedmetadata', updatepcPlayerState);
    audioPlayer.value.removeEventListener('volumechange', updatepcPlayerState);
    audioPlayer.value.removeEventListener('ended', () => {
        if(isPcPlaying.value) {
            emit('play', props.episode.id, 'pc');
        }
    });
  }
  
  if (mpdStatusInterval) {
    clearInterval(mpdStatusInterval);
  }
});
</script>

<style scoped>
/* Add any specific styles here if needed */
</style>
