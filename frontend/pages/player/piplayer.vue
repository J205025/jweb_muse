<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal">
    
    <navbar />

    <main class="container mx-auto mt-1 mb-6 px-2 sm:px-4 md:px-6 pb-6 pt-0 min-h-screen space-y-5">
      <div>
        <MediaCategoryBar group="pi">
          <template #right>
            <div class="px-3 py-1.5 border border-gray-300 rounded-lg text-sm bg-white shadow-sm flex items-center gap-2">
              <span class="font-bold">MPD Status:</span>
              <span
                :class="{
                  'text-green-500': isMpdNormal,
                  'text-red-500': !isMpdNormal
                }"
                class="font-semibold"
              >
                {{ isMpdNormal ? 'Normal' : 'Abnormal' }}
              </span>
            </div>
          </template>
        </MediaCategoryBar>
        <div class="bg-white p-6 rounded-xl shadow-xl">
          <div class="text-center mb-5 space-y-1.5">
          <div class="flex justify-center">
            <span
              v-if="isLiveStream"
              class="px-3 py-0.5 rounded-full text-xs font-bold bg-red-100 text-red-600 animate-pulse"
            >
              ● LIVE 廣播
            </span>
            <span
              v-else-if="mpdStatus.state === 'play'"
              class="px-3 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-700"
            >
              ▶ 播放中
            </span>
            <span
              v-else
              class="px-3 py-0.5 rounded-full text-xs font-bold bg-gray-100 text-gray-600"
            >
              ⏸ 已暫停
            </span>
          </div>
          <p v-if="isLiveStream" class="text-gray-900 text-xl sm:text-2xl font-extrabold">{{ channelName || displayTitle || 'Live Radio' }}</p>
          <p v-else class="text-gray-900 text-xl sm:text-2xl font-extrabold">{{ displayTitle || '尚未播放曲目' }}</p>
          <p v-if="!isLiveStream && (displayArtist || displayAlbum)" class="text-gray-500 text-sm">
            <span v-if="displayArtist">{{ displayArtist }}</span>
            <span v-if="displayArtist && displayAlbum"> · </span>
            <span v-if="displayAlbum">{{ displayAlbum }}</span>
          </p>
        </div>

        <div class="mb-6">
            <div v-if="!isLiveStream">
                <div class="flex justify-between text-sm text-gray-600 mb-2">
                    <span>{{ formatTime(elapsed) }}</span>
                    <span>{{ formatTime(duration) }}</span>
                </div>
                <div 
                    class="w-full bg-gray-200 rounded-full h-2 cursor-pointer"
                    @click="seek($event)"
                >
                    <div 
                        class="bg-blue-600 h-2 rounded-full transition-all duration-100"
                        :style="{ width: progressPercentage + '%' }"
                    ></div>
                </div>
            </div>

            <div v-else class="text-center py-2">
                <span class="text-red-500 font-bold text-lg animate-pulse">🔴 LIVE</span>
                <p class="text-gray-500 text-sm mt-1">Elapsed: {{ formatTime(elapsed) }}</p>
            </div>
        </div>

        <div class="flex flex-wrap items-center justify-center gap-2 sm:gap-3 mb-6">
          <button
            @click="skipSeconds(-15)"
            :disabled="isLiveStream || !duration"
            class="px-2.5 py-1.5 rounded-full text-xs font-bold bg-gray-100 hover:bg-gray-200 text-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition"
            title="快退 15 秒"
          >
            -15s
          </button>

          <button
            @click="prevSong"
            class="bg-gray-200 hover:bg-gray-300 p-2 sm:p-3 rounded-full transition-colors duration-200"
          >
            <svg class="w-5 h-5 sm:w-6 sm:h-6" fill="currentColor" viewBox="0 0 20 20">
              <path d="M8.445 14.832A1 1 0 0010 14v-2.798l5.445 3.63A1 1 0 0017 14V6a1 1 0 00-1.555-.832L10 8.798V6a1 1 0 00-1.555-.832l-6 4a1 1 0 000 1.664l6 4z"/>
            </svg>
          </button>

          <button
            @click="togglePlayPause"
            class="w-16 h-16 sm:w-20 sm:h-20 rounded-full bg-blue-500 hover:bg-blue-600 focus:outline-none text-white transition-colors duration-200 flex items-center justify-center shadow-lg"
          >
            <svg v-if="mpdStatus.state === 'play'" class="w-8 h-8 sm:w-10 sm:h-10" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zM7 8a1 1 0 012 0v4a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v4a1 1 0 102 0V8a1 1 0 00-1-1z" clipRule="evenodd"/>
            </svg>
            <svg v-else class="w-8 h-8 sm:w-10 sm:h-10" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832L12 10.202V12a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2A1 1 0 0012 8v1.798l-2.445-1.63z" clipRule="evenodd"/>
            </svg>
          </button>

          <button
            @click="nextSong"
            class="bg-gray-200 hover:bg-gray-300 p-2 sm:p-3 rounded-full transition-colors duration-200"
          >
            <svg class="w-5 h-5 sm:w-6 sm:h-6" fill="currentColor" viewBox="0 0 20 20">
              <path d="M4.555 5.168A1 1 0 003 6v8a1 1 0 001.555.832L10 11.202V14a1 1 0 001.555.832l6-4a1 1 0 000-1.664l-6-4A1 1 0 0010 6v2.798l-5.445-3.63z"/>
            </svg>
          </button>

          <button
            @click="skipSeconds(15)"
            :disabled="isLiveStream || !duration"
            class="px-2.5 py-1.5 rounded-full text-xs font-bold bg-gray-100 hover:bg-gray-200 text-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition"
            title="快進 15 秒"
          >
            +15s
          </button>
          
          <!-- Regular Playlist Button -->
          <button @click="toggleRegularPlaylist" :disabled="!currentSong.file || isLiveStream" class="p-2 sm:p-3 rounded-full transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed">
            <svg v-if="isCurrentSongInRegularPlaylist" xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 sm:h-6 sm:w-6 text-green-500" viewBox="0 0 20 20" fill="currentColor">
              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
            </svg>
            <svg v-else xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 sm:h-6 sm:w-6 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.539 1.118l-3.975-2.888a1 1 0 00-1.175 0l-3.976 2.888c-.783.57-1.838-.197-1.539-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
            </svg>
          </button>
          
          <!-- Favorite Button -->
          <button @click="toggleFavorite" :disabled="!currentSong.file || isLiveStream" class="p-2 sm:p-3 rounded-full transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed">
            <svg v-if="isCurrentSongFavorite" class="w-5 h-5 sm:w-6 sm:w-6 text-red-500" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clip-rule="evenodd" />
            </svg>
            <svg v-else class="w-5 h-5 sm:w-6 sm:h-6 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 20 20">
              <path d="M17.5 9.16666C17.5 12.5 14.1667 15.8333 10 17.5C5.83333 15.8333 2.5 12.5 2.5 9.16666C2.5 7.04738 4.21401 5.33333 6.33333 5.33333C7.53594 5.33333 8.6425 5.84196 9.39999 6.69433L10 7.35766L10.6 6.69433C11.3575 5.84196 12.4641 5.33333 13.6667 5.33333C15.786 5.33333 17.5 7.04738 17.5 9.16666Z" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </div>

          <div class="flex flex-wrap items-center justify-center mt-6 space-y-4 md:justify-between md:space-y-0">
            <div class="flex items-center space-x-2">
              <input
                type="range"
                min="0"
                max="100"
                step="1"
                v-model="volume"
                @input="setVolume"
                class="w-full sm:w-24 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
              >
              <span class="text-sm text-gray-600 w-8">{{ volume }}</span>
            </div>
            <div class="flex flex-wrap items-center justify-center gap-2">
              
              <button
                @click="toggleRandom"
                :class="['p-2 rounded-full transition-colors duration-200', mpdStatus.random == 1 ? 'bg-blue-100 text-blue-600' : 'text-gray-600 hover:text-gray-800']"
              ><svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M5 2a1 1 0 011 1v1h1a1 1 0 010 2H6v1a1 1 0 01-2 0V6H3a1 1 0 010-2h1V3a1 1 0 011-1zm0 10a1 1 0 011 1v1h1a1 1 0 110 2H6v1a1 1 0 11-2 0v-1H3a1 1 0 110-2h1v-1a1 1 0 011-1zM12 2a1 1 0 01.967.744L14.146 7.2 17.5 9.134a1 1 0 010 1.732L14.146 12.8l-1.179 4.456a1 1 0 01-1.856-.288L12.382 12H10a1 1 0 110-2h2.382l-.271-4.968A1 1 0 0112 2z" clip-rule="evenodd"></path></svg></button>
              
              <button
                @click="toggleRepeat"
                :class="['p-2 rounded-full transition-colors duration-200', mpdStatus.repeat == 1 || mpdStatus.single == 1 ? 'bg-blue-100 text-blue-600' : 'text-gray-600 hover:text-gray-800']"
              >
                <svg v-if="mpdStatus.single == 1" class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path d="M5.05 4.05a7 7 0 000 9.9 7 7 0 009.9 0a1 1 0 111.414 1.414 9 9 0 01-12.728 0 9 9 0 010-12.728A9 9 0 0110 1.05a1 1 0 110 2 7 7 0 00-4.95 1zM14.95 15.95a7 7 0 000-9.9 7 7 0 00-9.9 0a1 1 0 11-1.414-1.414 9 9 0 0112.728 0 9 9 0 010 12.728A9 9 0 0110 18.95a1 1 0 110-2 7 7 0 004.95-1z"></path></svg>
                <svg v-else class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path d="M5 12V7H3l4-4 4 4H9v5a1 1 0 01-1 1H5zm10 1v5h2l-4 4-4-4h2V8a1 1 0 011-1h3z"></path></svg>
              </button>

              <button
                @click="cycleSleepTimer"
                :class="['p-2 rounded w-24 sm:w-28 text-center transition-colors duration-200 font-semibold', activeSleepDuration ? 'bg-blue-100 text-blue-600' : 'text-gray-600 hover:text-gray-800 bg-gray-100 hover:bg-gray-200']"
                title="Cycle Sleep Timer"
              >
                <div class="flex items-center justify-center">
                  <svg class="w-5 h-5 mr-1" fill="currentColor" viewBox="0 0 20 20"><path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z"></path></svg>
                  <span v-if="sleepTimeRemaining !== null">{{ formatTime(sleepTimeRemaining) }}</span>
                  <span v-else>Sleep</span>
                </div>
              </button>
            </div>
          </div>

        <div class="mt-4 text-center text-sm text-gray-500">
          <span v-if="mpdStatus.playlistlength > 0">
            Track {{ parseInt(mpdStatus.song) + 1 }} of {{ mpdStatus.playlistlength }}
          </span>
          <span v-if="mpdStatus.random == 1" class="ml-2">(Shuffle)</span>
          <span v-if="mpdStatus.repeat == 1 && mpdStatus.single == 0" class="ml-2">(Repeat All)</span>
          <span v-if="mpdStatus.single == 1" class="ml-2">(Repeat One)</span>
        </div>
        </div>
      </div>
      
      <!-- Stored Playlists Section -->
      <div class="bg-white p-6 rounded-lg shadow-xl mt-4">
        <label for="load-playlist-select" class="block text-xl font-bold mb-3 text-gray-800">選擇歌單:</label>
        <div class="flex space-x-2">
            <select
              id="load-playlist-select"
              v-model="selectedStoredPlaylist"
              @change="clearQueueAndLoadPlaylist"
              class="block w-full p-3 text-base sm:text-lg font-medium text-gray-800 bg-gray-50 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500"
            >
              <option disabled selected value="">-- Choose a playlist --</option>
              <option v-for="name in sortedStoredPlaylists" 
                      :key="name.playlist" 
                      :value="name.playlist"
                      :style="{ color: name.playlist === '我的最愛' ? 'red' : (name.playlist === '定期播放' ? 'green' : 'black') }">
                {{ name.playlist }}
              </option>
            </select>
        </div>
      </div>


      <!-- Current Playing Queue -->
      <div class="bg-white p-6 rounded-xl shadow-xl">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3">
          <h2 class="text-xl font-bold text-gray-800">播放佇列 ({{ queue.length }})</h2>
          <div class="flex flex-wrap items-center gap-2">
            <input
              v-if="queue.length > 0"
              type="text"
              v-model="queueSearch"
              placeholder="搜尋佇列曲目..."
              class="w-full sm:w-56 px-3 py-1.5 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              v-if="queue.length > 0"
              @click="clearQueue"
              class="bg-red-500 hover:bg-red-600 text-white font-semibold py-1.5 px-3 rounded-lg text-sm transition"
            >
              清空佇列
            </button>
          </div>
        </div>
        <div v-if="queue.length > 0" class="max-h-96 overflow-y-auto">
          <ul class="list-none bg-gray-50 p-3 rounded-lg space-y-1">
            <li
              v-for="song in filteredQueue"
              :key="song.id"
              @click="playSongById(song.id)"
              class="text-gray-800 px-3 py-2.5 rounded-lg truncate cursor-pointer hover:bg-blue-50 transition text-base sm:text-lg"
              :class="{ 'bg-blue-100 text-blue-900 font-semibold border-l-4 border-blue-600': song.id == mpdStatus.songid }"
            >
              {{ +song.pos + 1 }}. {{ song.file }}
            </li>
            <li v-if="filteredQueue.length === 0" class="text-center text-gray-500 py-4 text-sm">
              找不到符合的曲目
            </li>
          </ul>
        </div>
        <div v-else class="text-gray-500 text-sm py-4 text-center">目前播放佇列為空</div>
      </div>

      <!-- Cron Job Section -->
      <div class="bg-white p-6 rounded-xl shadow-xl mt-4 space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-gray-200">
          <h2 class="text-xl font-bold text-gray-800">定期播放設定</h2>
          <span
            v-if="cronJobs.length > 0"
            class="px-3 py-1 rounded-full text-sm font-semibold bg-green-100 text-green-800"
          >
            已啟用：{{ formatCronSchedule(cronJobs[0].schedule) }}
          </span>
          <span
            v-else
            class="px-3 py-1 rounded-full text-sm font-semibold bg-gray-100 text-gray-600"
          >
            尚未設定
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 items-start">
          <!-- 時間選擇 -->
          <div class="space-y-3">
            <label for="cron-time" class="block text-sm font-semibold text-gray-700">播放時間</label>
            <input
              id="cron-time"
              type="time"
              v-model="cronTime"
              class="block w-full sm:w-48 px-4 py-2.5 text-2xl font-bold text-gray-900 bg-gray-50 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-xs text-gray-500">常用：</span>
              <button
                v-for="preset in ['07:30', '08:00', '12:00', '21:00']"
                :key="preset"
                type="button"
                @click="cronTime = preset"
                :class="cronTime === preset ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
                class="px-2.5 py-1 rounded-full text-xs font-semibold transition"
              >
                {{ preset }}
              </button>
            </div>
          </div>

          <!-- 重複頻率 -->
          <div class="space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <label class="block text-sm font-semibold text-gray-700">重複星期</label>
              <div class="flex flex-wrap gap-1.5">
                <button
                  type="button"
                  @click="setCronDaysPreset([0, 1, 2, 3, 4, 5, 6])"
                  class="px-2.5 py-1 rounded-full bg-gray-200 hover:bg-gray-300 text-gray-700 text-xs font-semibold transition"
                >
                  每天
                </button>
                <button
                  type="button"
                  @click="setCronDaysPreset([1, 2, 3, 4, 5])"
                  class="px-2.5 py-1 rounded-full bg-gray-200 hover:bg-gray-300 text-gray-700 text-xs font-semibold transition"
                >
                  平日 (一~五)
                </button>
                <button
                  type="button"
                  @click="setCronDaysPreset([0, 6])"
                  class="px-2.5 py-1 rounded-full bg-gray-200 hover:bg-gray-300 text-gray-700 text-xs font-semibold transition"
                >
                  週末 (六日)
                </button>
              </div>
            </div>

            <div class="flex flex-wrap gap-2">
              <button
                v-for="(dayName, index) in shortDaysOfWeek"
                :key="index"
                type="button"
                @click="toggleCronDay(index)"
                :class="cronDayOfWeek.includes(index) ? 'bg-blue-600 text-white shadow-sm' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
                class="w-10 h-10 rounded-full text-sm font-bold transition flex items-center justify-center"
              >
                {{ dayName }}
              </button>
            </div>
          </div>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-gray-100">
          <div class="text-sm font-semibold text-green-600">
            {{ cronFeedbackMsg }}
          </div>
          <div class="flex flex-wrap gap-2">
            <button
              @click="setCronJob"
              class="px-5 py-2.5 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg shadow-sm transition"
            >
              {{ cronJobs.length > 0 ? '更新排程' : '儲存排程' }}
            </button>
            <button
              v-if="cronJobs.length > 0"
              @click="deleteCronJob"
              class="px-5 py-2.5 bg-red-500 hover:bg-red-600 text-white font-semibold rounded-lg shadow-sm transition"
            >
              刪除排程
            </button>
          </div>
        </div>
      </div>

      <pi_radiocard />

    </main>
    
    <footer />
  </div>
</template>

<script setup>
useHead({ title: '音響播放' });
import { ref, onMounted, onBeforeUnmount, computed } from 'vue';
import { useRouter } from 'vue-router';
import pi_radiocard from '~/components/pi_radiocard.vue';

const channelName = useState('channelName');
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const router = useRouter();

const mpdStatus = ref({});
const currentSong = ref({});
const queue = ref([]);
const queueSearch = ref('');
const filteredQueue = computed(() => {
  const q = queueSearch.value.trim().toLowerCase();
  if (!q) return queue.value;
  return queue.value.filter(song => String(song.file || '').toLowerCase().includes(q));
});
const storedPlaylists = ref([]);
const selectedStoredPlaylist = ref('');
const cronJobs = ref([]);
const cronHour = ref(8);
const cronMinute = ref(0);
const cronDayOfWeek = ref([]); // 0=Sunday, 1=Monday, ..., 6=Saturday
const daysOfWeek = ['週日', '週一', '週二', '週三', '週四', '週五', '週六'];
const shortDaysOfWeek = ['日', '一', '二', '三', '四', '五', '六'];
const cronFeedbackMsg = ref('');

const cronTime = computed({
  get: () => `${String(cronHour.value).padStart(2, '0')}:${String(cronMinute.value).padStart(2, '0')}`,
  set: (val) => {
    if (!val || !val.includes(':')) return;
    const [h, m] = val.split(':').map(Number);
    if (!isNaN(h) && !isNaN(m)) {
      cronHour.value = h;
      cronMinute.value = m;
    }
  }
});

const toggleCronDay = (dayIndex) => {
  if (cronDayOfWeek.value.includes(dayIndex)) {
    cronDayOfWeek.value = cronDayOfWeek.value.filter(d => d !== dayIndex);
  } else {
    cronDayOfWeek.value = [...cronDayOfWeek.value, dayIndex].sort((a, b) => a - b);
  }
};

const setCronDaysPreset = (daysArr) => {
  cronDayOfWeek.value = [...daysArr];
};
const favoritePlaylistSongs = ref([]);
const regularPlaylistSongs = ref([]);
const userSettings = ref({
  id3tagDisplaytype: true,
});

const sleepDurations = [5, 10, 15, 20, 25, 30, 35, 40, 50, 60];
const activeSleepDuration = ref(null);
const sleepTimeRemaining = ref(null);
const sleepTimerId = ref(null);

const volume = ref(0);
const duration = ref(0);
const elapsed = ref(0);
let pollInterval;

const isMpdNormal = computed(() => {
  return mpdStatus.value && Object.keys(mpdStatus.value).length > 0 && mpdStatus.value.state !== undefined;
});

const sortedStoredPlaylists = computed(() => {
  const playlists = [...storedPlaylists.value];
  const favoriteName = '我的最愛';
  const regularPlayName = '定期播放';

  let favoritePlaylist = null;
  let regularPlaylist = null;
  const otherPlaylists = [];

  playlists.forEach(p => {
    if (p.playlist === favoriteName) {
      favoritePlaylist = p;
    } else if (p.playlist === regularPlayName) {
      regularPlaylist = p;
    } else {
      otherPlaylists.push(p);
    }
  });

  const result = [];
  if (favoritePlaylist) {
    result.push(favoritePlaylist);
  }
  if (regularPlaylist) {
    result.push(regularPlaylist);
  }
  result.push(...otherPlaylists);
  
  return result;
});
const isLiveStream = computed(() => {
  return currentSong.value.file && (currentSong.value.file.startsWith('http://') || currentSong.value.file.startsWith('https://'));
});

const progressPercentage = computed(() => {
  return duration.value > 0 ? (elapsed.value / duration.value) * 100 : 0;
});

const displayTitle = computed(() => {
  if (!currentSong.value || !currentSong.value.file) return 'No song playing';
  if (userSettings.value.id3tagDisplaytype) {
    return currentSong.value.title || 'No song playing';
  }
  const parts = currentSong.value.file.split('/');
  if (parts.length > 0) {
    const fileName = parts[parts.length - 1];
    // Remove file extension
    return fileName.substring(0, fileName.lastIndexOf('.')) || fileName;
  }
  return 'No song playing';
});

const displayArtist = computed(() => {
  if (!currentSong.value || !currentSong.value.file) return '';
  if (userSettings.value.id3tagDisplaytype) {
    return currentSong.value.artist || '';
  }
  const parts = currentSong.value.file.split('/');
  if (parts.length >= 3) {
    return parts[parts.length - 3];
  }
  return '';
});

const displayAlbum = computed(() => {
  if (!currentSong.value || !currentSong.value.file) return '';
  if (userSettings.value.id3tagDisplaytype) {
    return currentSong.value.album || '';
  }
  const parts = currentSong.value.file.split('/');
  if (parts.length >= 2) {
    return parts[parts.length - 2];
  }
  return '';
});

const fetchUserSettings = async () => {
  const token = localStorage.getItem('authToken');
  if (!token) return;

  try {
    const response = await $fetch(`${apiBase}/users/me/`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
    if (response.settings) {
      userSettings.value = response.settings;
    }
  } catch (error) {
    console.error('Error fetching user settings:', error);
  }
};

const fetchMpdStatus = async () => {
  try {
    const token = localStorage.getItem('authToken');
    const response = await $fetch(`${apiBase}/pi_mpd_status`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    mpdStatus.value = response;
    volume.value = response.volume;
    duration.value = parseFloat(response.duration) || 0;
    elapsed.value = parseFloat(response.elapsed) || 0;
    
    if (mpdStatus.value.songid) {
        fetchCurrentSong();
    } else {
        currentSong.value = {};
    }

  } catch (error) {
    console.error('Error fetching MPD status:', error);
  }
};

const fetchCurrentSong = async () => {
    try {
        const token = localStorage.getItem('authToken');
        const response = await $fetch(`${apiBase}/pi_queue_current_song`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        currentSong.value = response;
    } catch (error) {
        console.error('Error fetching current song:', error);
        currentSong.value = {};
    }
}

const fetchQueue = async () => {
  try {
    const token = localStorage.getItem('authToken');
    const response = await $fetch(`${apiBase}/pi_queue_songs`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    queue.value = response;
  } catch (error) {
    console.error('Error fetching queue:', error);
  }
};

const fetchStoredPlaylists = async () => {
  try {
    const token = localStorage.getItem('authToken');
    const response = await $fetch(`${apiBase}/pi_get_playlists_List`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    storedPlaylists.value = response;
  } catch (error) {
    console.error('Error fetching stored playlists:', error);
  }
};

const fetchPlaylistSongs = async (playlistName) => {
  try {
    const token = localStorage.getItem('authToken');
    const response = await $fetch(`${apiBase}/pi_playlist_songs/${encodeURIComponent(playlistName)}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    return response; 
  } catch (error) {
    console.error(`Error fetching songs for playlist ${playlistName}:`, error);
    return [];
  }
};

const fetchCronJobs = async () => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const response = await $fetch(`${apiBase}/api/cron?task_name=cron_mpd_task.py`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    cronJobs.value = response;
    if (response.length > 0) {
      const schedule = response[0].schedule;
      // Example schedule: "0 8 * * *"
      const parts = schedule.split(' ');
      cronMinute.value = parseInt(parts[0], 10);
      cronHour.value = parseInt(parts[1], 10);
      const dayOfWeekPart = parts[4];
      if (dayOfWeekPart === '*') {
        cronDayOfWeek.value = [0, 1, 2, 3, 4, 5, 6];
      } else {
        cronDayOfWeek.value = dayOfWeekPart.split(',').map(Number);
      }
    }
  } catch (error) {
    console.error('Error fetching cron jobs:', error);
  }
};

const setCronJob = async () => {
  if (cronHour.value < 0 || cronHour.value > 23 || cronMinute.value < 0 || cronMinute.value > 59) {
    alert('Invalid hour or minute.');
    return;
  }
  try {
    const token = localStorage.getItem('authToken');
    await $fetch(`${apiBase}/api/cron`, {
      method: 'POST',
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: { task_name: 'cron_mpd_task.py', hour: cronHour.value, minute: cronMinute.value, day_of_week: cronDayOfWeek.value }
    });
    await fetchCronJobs();
    cronFeedbackMsg.value = '✓ 排程已更新';
    setTimeout(() => { cronFeedbackMsg.value = ''; }, 3000);
  } catch (error) {
    console.error('Error setting cron job:', error);
    alert('Failed to set cron job.');
  }
};

const deleteCronJob = async () => {
  if (!confirm('Are you sure you want to delete the scheduled job?')) return;
  try {
    const token = localStorage.getItem('authToken');
    await $fetch(`${apiBase}/api/cron?task_name=cron_mpd_task.py`, {
      method: 'DELETE',
      headers: token ? { Authorization: `Bearer ${token}` } : {}
    });
    cronJobs.value = []; // Clear local display
    cronHour.value = 8;
    cronMinute.value = 0;
    cronDayOfWeek.value = [];
    cronFeedbackMsg.value = '✓ 已刪除定期播放排程';
    setTimeout(() => { cronFeedbackMsg.value = ''; }, 3000);
  } catch (error) {
    console.error('Error deleting cron job:', error);
    alert('Failed to delete cron job.');
  }
};

const formatCronSchedule = (schedule) => {
  if (!schedule) return 'Not set';
  const parts = schedule.split(' ');
  const minute = parts[0];
  const hour = parts[1];
  const dayOfWeekPart = parts[4];

  let days = '';
  if (dayOfWeekPart === '*') {
    days = '每天';
  } else {
    const selectedDays = dayOfWeekPart.split(',').map(Number);
    if (selectedDays.length === 7) {
      days = '每天';
    } else {
      days = selectedDays.map(dayIndex => daysOfWeek[dayIndex]).join(', ');
    }
  }

  return `${days} ${hour.padStart(2, '0')}:${minute.padStart(2, '0')}`;
};

const isCurrentSongFavorite = computed(() => {
  if (!currentSong.value.file) return false;
  return favoritePlaylistSongs.value.includes(currentSong.value.file);
});

const isCurrentSongInRegularPlaylist = computed(() => {
  if (!currentSong.value.file) return false;
  return regularPlaylistSongs.value.includes(currentSong.value.file);
});

const togglePlayPause = async () => {
  try {
    const token = localStorage.getItem('authToken');
    await $fetch(`${apiBase}/pi_pause`, { 
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    fetchMpdStatus();
  } catch (error)
 {
    console.error('Error toggling play/pause:', error);
  }
};

const nextSong = async () => {
  try {
    const token = localStorage.getItem('authToken');
    await $fetch(`${apiBase}/pi_next`, { 
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    fetchMpdStatus();
  } catch (error) {
    console.error('Error playing next song:', error);
  }
};

const prevSong = async () => {
  try {
    const token = localStorage.getItem('authToken');
    await $fetch(`${apiBase}/pi_prev`, { 
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    fetchMpdStatus();
  } catch (error) {
    console.error('Error playing previous song:', error);
  }
};

const setVolume = async () => {
  try {
    const token = localStorage.getItem('authToken');
    await $fetch(`${apiBase}/pi_setvol/${volume.value}`, { 
        method: 'PUT',
        headers: { 'Authorization': `Bearer ${token}` }
    });
  }  catch (error) {
    console.error('Error setting volume:', error);
  }
};

const seek = async (event) => {
    if (duration.value === 0) return;
    const rect = event.currentTarget.getBoundingClientRect();
    const percentage = (event.clientX - rect.left) / rect.width;
    const time = percentage * duration.value;
    try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_seekcur/${time}`, { 
            method: 'PUT',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchMpdStatus();
    } catch (error) {
        console.error('Error seeking:', error);
    }
}

const skipSeconds = async (delta) => {
    if (isLiveStream.value || !duration.value) return;
    const target = Math.max(0, Math.min(duration.value, elapsed.value + delta));
    try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_seekcur/${target}`, {
            method: 'PUT',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchMpdStatus();
    } catch (error) {
        console.error('Error skipping:', error);
    }
}

const playSongById = async (songId) => {
    try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_playid/${songId}`, { 
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchMpdStatus();
    } catch (error) {
        console.error('Error playing song by id:', error);
    }
}

const clearQueue = async () => {
    if (!confirm('Are you sure you want to clear the queue?')) return;
    try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_queue_clearsongs`, { 
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchQueue();
        fetchMpdStatus();
    } catch (error) {
        console.error('Error clearing queue:', error);
    }
}

const clearQueueAndLoadPlaylist = async () => {
    if (!selectedStoredPlaylist.value) {
        return;
    }
    try {
        const token = localStorage.getItem('authToken');
        // 1. Clear the queue (without confirmation)
        await $fetch(`${apiBase}/pi_queue_clearsongs`, { 
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        // 2. Load the new playlist
        await $fetch(`${apiBase}/pi_queue_loadfrom_playlist/${selectedStoredPlaylist.value}`, { 
            method: 'GET',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        // 3. Refresh queue and status
        fetchQueue();
        fetchMpdStatus();
    } catch (error) {
        console.error('Error clearing queue and loading playlist:', error);
    }
}

const toggleRepeat = async () => {
    const isRepeat = mpdStatus.value.repeat == 1;
    const isSingle = mpdStatus.value.single == 1;

    let nextRepeat = 0;
    let nextSingle = 0;

    if (!isRepeat && !isSingle) {
        // From None to Repeat All
        nextRepeat = 1;
        nextSingle = 0;
    } else if (isRepeat && !isSingle) {
        // From Repeat All to Repeat One
        nextRepeat = 1;
        nextSingle = 1;
    } else { // isSingle is true
        // From Repeat One to None
        nextRepeat = 0;
        nextSingle = 0;
    }

    try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_playmode?repeat=${nextRepeat}&single=${nextSingle}`, { 
            method: 'PUT',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchMpdStatus();
    } catch (error) {
        console.error('Error toggling repeat mode:', error);
    }
}

const toggleRandom = async () => {
    const randomState = mpdStatus.value.random == 1 ? 0 : 1;
    try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_playmode?random=${randomState}`, { 
            method: 'PUT',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchMpdStatus();
    } catch (error) {
        console.error('Error toggling random:', error);
    }
}

const cycleSleepTimer = () => {
  if (sleepTimerId.value) {
    clearInterval(sleepTimerId.value);
    sleepTimerId.value = null;
  }

  let nextIndex;
  if (activeSleepDuration.value === null) {
    nextIndex = 0;
  } else {
    const currentIndex = sleepDurations.indexOf(activeSleepDuration.value);
    nextIndex = currentIndex + 1;
  }

  if (nextIndex >= sleepDurations.length) {
    activeSleepDuration.value = null;
    sleepTimeRemaining.value = null;
    return;
  }

  activeSleepDuration.value = sleepDurations[nextIndex];
  sleepTimeRemaining.value = activeSleepDuration.value * 60;

  sleepTimerId.value = setInterval(async () => {
    if (sleepTimeRemaining.value > 0) {
      sleepTimeRemaining.value--;
    } else {
      try {
        const token = localStorage.getItem('authToken');
        await $fetch(`${apiBase}/pi_pause`, { 
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        fetchMpdStatus();
      } catch (error) {
        console.error('Error stopping player from sleep timer:', error);
      }
      clearInterval(sleepTimerId.value);
      sleepTimerId.value = null;
      activeSleepDuration.value = null;
      sleepTimeRemaining.value = null;
    }
  }, 1000);
};

const toggleFavorite = async () => {
  if (!currentSong.value || !currentSong.value.file || isLiveStream.value) {
    alert('No song selected or it is a live stream.');
    return;
  }

  const playlistName = '我的最愛';
  const songFile = currentSong.value.file;

  try {
    const token = localStorage.getItem('authToken');
    // Refresh the playlist songs before checking
    favoritePlaylistSongs.value = await fetchPlaylistSongs(playlistName);
    const songIndex = favoritePlaylistSongs.value.indexOf(songFile);

    if (songIndex !== -1) {
      // Song is in favorites, so remove it
      await $fetch(`${apiBase}/pi_playlistdeletesong`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: { pi_plname: playlistName, songpos: songIndex }
      });

    } else {
      // Song is not in favorites, so add it
      await $fetch(`${apiBase}/pi_playlist_adduri/${encodeURIComponent(playlistName)}/${encodeURIComponent(songFile)}`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });

    }

    // Refresh favorite songs list to update UI
    favoritePlaylistSongs.value = await fetchPlaylistSongs(playlistName);
  } catch (error) {
    console.error('Error toggling favorite status:', error);
    alert('Failed to update favorites.');
  }
};

const toggleRegularPlaylist = async () => {
  if (!currentSong.value || !currentSong.value.file || isLiveStream.value) {
    alert('No song selected or it is a live stream.');
    return;
  }

  const playlistName = '定期播放';
  const songFile = currentSong.value.file;

  try {
    const token = localStorage.getItem('authToken');
    // Refresh the playlist songs before checking
    regularPlaylistSongs.value = await fetchPlaylistSongs(playlistName);
    const songIndex = regularPlaylistSongs.value.indexOf(songFile);

    if (songIndex !== -1) {
      // Song is in playlist, so remove it
      await $fetch(`${apiBase}/pi_playlistdeletesong`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: { pi_plname: playlistName, songpos: songIndex }
      });

    } else {
      // Song is not in playlist, so add it
      await $fetch(`${apiBase}/pi_playlist_adduri/${encodeURIComponent(playlistName)}/${encodeURIComponent(songFile)}`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });

    }

    // Refresh regular playlist songs list to update UI
    regularPlaylistSongs.value = await fetchPlaylistSongs(playlistName);
  } catch (error) {
    console.error('Error toggling regular playlist status:', error);
    alert('Failed to update regular playlist.');
  }
};


const formatTime = (seconds) => {
  if (isNaN(seconds) || seconds < 0) return '0:00';
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
};

onMounted(async () => {
    const token = localStorage.getItem('authToken');
    if (!token) {
        router.push('/login');
        return;
    }
    await fetchMpdStatus();
    fetchQueue();
    fetchStoredPlaylists();
    fetchCronJobs();
    fetchUserSettings();
    favoritePlaylistSongs.value = await fetchPlaylistSongs('我的最愛'); // Fetch favorite songs on mount
    regularPlaylistSongs.value = await fetchPlaylistSongs('定期播放');
    pollInterval = setInterval(() => {
        fetchMpdStatus();
        fetchQueue(); // To keep queue updated
    }, 1000); // Poll every 3 seconds
});

onBeforeUnmount(() => {
  clearInterval(pollInterval);
  if (sleepTimerId.value) {
    clearInterval(sleepTimerId.value);
  }
});

</script>

<style scoped>
/* Custom slider styling */
.slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  height: 16px;
  width: 16px;
  border-radius: 50%;
  background: #3b82f6;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.slider::-moz-range-thumb {
  height: 16px;
  width: 16px;
  border-radius: 50%;
  background: #3b82f6;
  cursor: pointer;
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}
</style>