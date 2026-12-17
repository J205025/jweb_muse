<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen flex flex-col">
    <navbar />

    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0 flex-grow">
      <div class="h-9" aria-hidden="true"></div>
      <div class="bg-white pt-4 px-8 pb-8 rounded-lg shadow-xl mb-8">
        <h1 class="text-3xl font-extrabold text-gray-900 mb-4">閱讀聽力</h1>

        <!-- 頻道切換列 + 改名/刪除 + 加入頻道 -->
        <div class="flex flex-wrap justify-between items-center gap-3 mb-6 pb-4 border-b border-gray-200">
          <div class="flex flex-wrap items-center gap-2">
            <button
              v-for="ch in channels"
              :key="ch.folder"
              @click="selectChannel(ch.folder)"
              :class="currentFolder === ch.folder ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold"
            >
              {{ ch.label }}
            </button>

            <template v-if="channels.length > 0 && currentFolder">
              <button
                type="button"
                @click="renameCurrentChannel"
                :disabled="isAddingChannel"
                class="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 hover:bg-amber-200 text-amber-800 transition disabled:opacity-50"
                title="為目前頻道改名"
              >
                改名
              </button>
              <button
                type="button"
                @click="deleteCurrentChannel"
                :disabled="isAddingChannel"
                class="px-2.5 py-1 rounded-full text-xs font-semibold bg-red-100 hover:bg-red-200 text-red-700 transition disabled:opacity-50"
                title="刪除目前頻道"
              >
                刪除
              </button>
            </template>
          </div>
          <div class="flex gap-2 items-center">
            <input
              v-model="newChannelName"
              type="text"
              placeholder="新頻道名稱"
              @keyup.enter="addChannel"
              class="border rounded px-2 py-1 text-sm"
            />
            <button
              @click="addChannel"
              :disabled="isAddingChannel"
              class="bg-green-500 hover:bg-green-600 disabled:opacity-50 text-white px-3 py-1 rounded text-sm font-bold"
            >
              {{ isAddingChannel ? '建立中...' : '加入頻道' }}
            </button>
          </div>
        </div>

        <!-- 曲目列表 -->
        <div class="bg-gray-50 border border-gray-200 p-6 rounded-lg mt-6">
          <div class="flex flex-wrap justify-between items-center gap-3 mb-3">
            <h3 class="text-xl font-semibold text-gray-800">選擇英文媒體 ({{ currentChannelLabel }}):</h3>
            <button
              @click="openUploadModal"
              class="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold py-2 px-4 rounded-lg shadow-sm transition"
            >
              上傳音檔 / Lyrics
            </button>
          </div>
          <div v-if="loading" class="bg-white border border-gray-200 p-6 rounded-lg text-center text-gray-500">
            載入中...
          </div>
          <ul v-else-if="pc_playlist_all.length > 0" class="list-none bg-white border border-gray-200 p-4 rounded-lg max-h-40 overflow-y-auto">
            <li
              v-for="(track, index) in pc_playlist_all"
              :key="track"
              @click="playTrack(track)"
              class="flex items-center justify-between gap-2 text-gray-700 p-1.5 rounded cursor-pointer hover:bg-blue-100"
              :class="{ 'bg-blue-200 font-semibold': track === selectedTrack }"
            >
              <span class="truncate">{{ index + 1 }}. {{ getTrackTitle(track) }}</span>
              <a
                :href="getTrackDownloadUrl(track)"
                @click.stop
                class="shrink-0 px-2.5 py-0.5 rounded bg-gray-100 hover:bg-blue-600 hover:text-white text-gray-700 text-xs font-semibold border border-gray-300 transition"
                title="下載音檔"
              >
                下載
              </a>
            </li>
          </ul>
          <div v-else class="bg-white border border-dashed border-gray-300 p-6 rounded-lg text-center text-gray-500">
            目前頻道（{{ currentChannelLabel }}）尚無音檔，可點選右上方「上傳音檔 / Lyrics」新增英文音檔與字幕。
          </div>
        </div>

        <!-- 播放器 -->
        <div v-if="pc_playlist_all.length > 0" class="bg-gray-50 border border-gray-200 p-6 rounded-lg mt-6">
          <div class="text-center mb-4">
            <p class="text-gray-700 font-bold text-lg">{{ trackTitle }}</p>
            <p class="text-gray-500 text-sm mt-1">
              <span v-if="trackArtist">{{ trackArtist }}</span>
              <span v-if="trackArtist && trackAlbum"> - </span>
              <span v-if="trackAlbum">{{ trackAlbum }}</span>
            </p>
          </div>

          <audio
            ref="audioPlayer"
            @loadedmetadata="onLoadedMetadata"
            @timeupdate="onTimeUpdate"
            @ended="onTrackEnded"
            @loadstart="isLoading = true"
            @canplay="handleCanPlay"
            @error="onAudioError"
            @canplaythrough="onCanPlayThrough"
            preload="metadata"
            class="w-full"
          ></audio>

          <div class="mb-6">
            <div v-if="!isPlayingLiveStream">
              <div class="flex justify-between text-sm text-gray-600 mb-2">
                <span>{{ formatTime(currentTime) }}</span>
                <span>{{ formatTime(duration) }}</span>
              </div>
              <div
                class="w-full bg-gray-200 rounded-full h-2 cursor-pointer"
                @click="seekTo($event)"
              >
                <div
                  class="bg-blue-600 h-2 rounded-full transition-all duration-100"
                  :style="{ width: progressPercentage + '%' }"
                ></div>
              </div>
            </div>
            <div v-else class="text-center py-2">
              <span class="text-red-500 font-bold text-lg animate-pulse">🔴 LIVE</span>
              <p class="text-gray-500 text-sm mt-1">Elapsed: {{ formatTime(currentTime) }}</p>
            </div>
          </div>

          <div class="flex items-center justify-center space-x-4 md:space-x-6">
            <button
              @click="previousTrack"
              :disabled="pc_playlist_all.length <= 1"
              class="p-2 rounded-full transition-colors duration-200 bg-gray-200 hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <svg class="w-5 h-5 md:w-6 md:h-6" fill="currentColor" viewBox="0 0 20 20">
                <path d="M8.445 14.832A1 1 0 0010 14v-2.798l5.445 3.63A1 1 0 0017 14V6a1 1 0 00-1.555-.832L10 8.798V6a1 1 0 00-1.555-.832l-6 4a1 1 0 000 1.664l6 4z" />
              </svg>
            </button>

            <button
              @click="togglePlayPause"
              :disabled="isLoading"
              class="w-16 h-16 md:w-24 md:h-24 rounded-full bg-blue-500 hover:bg-blue-600 focus:outline-none disabled:opacity-50 disabled:cursor-not-allowed text-white transition-colors duration-200 flex items-center justify-center shadow-lg"
            >
              <svg v-if="isLoading" class="w-8 h-8 md:w-12 md:h-12 animate-spin" fill="currentColor" viewBox="0 0 20 20">
                <path d="M4 2a2 2 0 00-2 2v12a2 2 0 002 2h12a2 2 0 002-2V4a2 2 0 00-2-2H4z" />
              </svg>
              <svg v-else-if="isPlaying" class="w-8 h-8 md:w-12 md:h-12" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zM7 8a1 1 0 012 0v4a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v4a1 1 0 102 0V8a1 1 0 00-1-1z" clip-rule="evenodd" />
              </svg>
              <svg v-else class="w-8 h-8 md:w-12 md:h-12" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832L12 10.202V12a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2A1 1 0 0012 8v1.798l-2.445-1.63z" clip-rule="evenodd" />
              </svg>
            </button>

            <button
              @click="nextTrack"
              :disabled="pc_playlist_all.length <= 1"
              class="p-2 rounded-full transition-colors duration-200 bg-gray-200 hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <svg class="w-5 h-5 md:w-6 md:h-6" fill="currentColor" viewBox="0 0 20 20">
                <path d="M4.555 5.168A1 1 0 003 6v8a1 1 0 001.555.832L10 11.202V14a1 1 0 001.555.832l6-4a1 1 0 000-1.664l-6-4A1 1 0 0010 6v2.798l-5.445-3.63z" />
              </svg>
            </button>
          </div>

          <div class="flex flex-col md:flex-row items-center justify-between mt-6 space-y-4 md:space-y-0">
            <div class="flex items-center space-x-2">
              <button @click="toggleMute" class="p-2 rounded-full text-gray-600 hover:text-gray-800">
                <svg v-if="isMuted || volume === 0" class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M9.383 3.076A1 1 0 0110 4v12a1 1 0 01-1.707.707L4.586 13H2a1 1 0 01-1-1V8a1 1 0 011-1h2.586l3.707-3.707a1 1 0 011.09-.217zM12.293 7.293a1 1 0 011.414 0L15 8.586l1.293-1.293a1 1 0 111.414 1.414L16.414 10l1.293 1.293a1 1 0 01-1.414 1.414L15 11.414l-1.293 1.293a1 1 0 01-1.414-1.414L13.586 10l-1.293-1.293a1 1 0 010-1.414z" clip-rule="evenodd"></path></svg>
                <svg v-else-if="volume < 0.5" class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M9.383 3.076A1 1 0 0110 4v12a1 1 0 01-1.707.707L4.586 13H2a1 1 0 01-1-1V8a1 1 0 011-1h2.586l3.707-3.707a1 1 0 011.09-.217zM12.146 6.146a.5.5 0 01.708 0l.646.647.646-.647a.5.5 0 11.708.708L13.207 8.5l1.647 1.646a.5.5 0 01-.708.708L12.5 9.207l-.646.647a.5.5 0 11-.708-.708L12.793 7.5l-1.647-1.646a.5.5 0 010-.708z" clip-rule="evenodd"></path></svg>
                <svg v-else class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M9.383 3.076A1 1 0 0110 4v12a1 1 0 01-1.707.707L4.586 13H2a1 1 0 01-1-1V8a1 1 0 011-1h2.586l3.707-3.707a1 1 0 011.09-.217zM15.657 6.343a1 1 0 00-1.414 1.414.5.5 0 000 .707l.707.707a1 1 0 101.414-1.414l-.707-.707a.5.5 0 000-.707zm1.414 5.657a1 1 0 01-1.414 0 .5.5 0 000-.707l-.707-.707a1 1 0 111.414-1.414l.707.707a.5.5 0 000 .707z" clip-rule="evenodd"></path></svg>
              </button>
              <input
                type="range"
                min="0"
                max="1"
                step="0.05"
                v-model="volume"
                @input="updateVolume"
                class="w-24 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
              >
              <span class="text-sm text-gray-600 w-8">{{ Math.round(volume * 100) }}</span>
            </div>

            <div class="flex items-center space-x-2">
              <button
                @click="togglePlaybackRate"
                class="p-2 rounded w-16 text-center transition-colors duration-200 text-gray-600 hover:text-gray-800 bg-gray-100 hover:bg-gray-200 font-semibold"
                title="Toggle Playback Speed"
              >
                {{ playbackRate.toFixed(2) }}x
              </button>

              <button
                @click="toggleShuffle"
                :class="['p-2 rounded-full transition-colors duration-200', shuffleMode ? 'bg-blue-100 text-blue-600' : 'text-gray-600 hover:text-gray-800']"
              >
                <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M5 2a1 1 0 011 1v1h1a1 1 0 010 2H6v1a1 1 0 01-2 0V6H3a1 1 0 010-2h1V3a1 1 0 011-1zm0 10a1 1 0 011 1v1h1a1 1 0 110 2H6v1a1 1 0 11-2 0v-1H3a1 1 0 110-2h1v-1a1 1 0 011-1zM12 2a1 1 0 01.967.744L14.146 7.2 17.5 9.134a1 1 0 010 1.732L14.146 12.8l-1.179 4.456a1 1 0 01-1.856-.288L12.382 12H10a1 1 0 110-2h2.382l-.271-4.968A1 1 0 0112 2z" clip-rule="evenodd"></path></svg>
              </button>

              <button
                @click="toggleRepeat"
                :class="['p-2 rounded-full transition-colors duration-200', repeatMode === 'none' ? 'text-gray-600 hover:text-gray-800' : 'bg-blue-100 text-blue-600']"
              >
                <svg v-if="repeatMode === 'one'" class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path d="M5.05 4.05a7 7 0 000 9.9 7 7 0 009.9 0a1 1 0 111.414 1.414 9 9 0 01-12.728 0 9 9 0 010-12.728A9 9 0 0110 1.05a1 1 0 110 2 7 7 0 00-4.95 1zM14.95 15.95a7 7 0 000-9.9 7 7 0 00-9.9 0a1 1 0 11-1.414-1.414 9 9 0 0112.728 0 9 9 0 010 12.728A9 9 0 0110 18.95a1 1 0 110-2 7 7 0 004.95-1z"></path></svg>
                <svg v-else class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20"><path d="M5 12V7H3l4-4 4 4H9v5a1 1 0 01-1 1H5zm10 1v5h2l-4 4-4-4h2V8a1 1 0 011-1h3z"></path></svg>
              </button>

              <button
                @click="cycleSleepTimer"
                :class="['p-2 rounded w-28 text-center transition-colors duration-200 font-semibold', activeSleepDuration ? 'bg-blue-100 text-blue-600' : 'text-gray-600 hover:text-gray-800 bg-gray-100 hover:bg-gray-200']"
                title="Cycle Sleep Timer"
              >
                <div class="flex items-center justify-center">
                  <svg class="w-5 h-5 mr-1" fill="currentColor" viewBox="0 0 20 20"><path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z"></path></svg>
                  <span v-if="sleepTimeRemaining !== null">{{ formatTime(sleepTimeRemaining) }}</span>
                  <span v-else>睡眠定時</span>
                </div>
              </button>
            </div>
          </div>

          <div class="mt-4 text-center text-sm text-gray-500">
            第 {{ currentTrackIndex + 1 }} / {{ pc_playlist_all.length }} 首
            <span v-if="shuffleMode" class="ml-2">(隨機)</span>
            <span v-if="repeatMode === 'all'" class="ml-2">(全部循環)</span>
            <span v-if="repeatMode === 'one'" class="ml-2">(單曲循環)</span>
          </div>
        </div>

        <!-- Lyrics Display Component -->
        <eng_lyricdisplay
          :trackPath="selectedTrack"
          :currentTime="currentTime"
          :isLiveStream="isPlayingLiveStream"
          :apiBase="apiBase"
          :folderName="currentFolder"
          :refreshKey="lyricsRefreshKey"
        />
      </div>
    </main>

    <!-- 上傳音檔與中英文 Lyrics Modal -->
    <div v-if="showUploadModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl w-full max-w-lg p-6">
        <div class="flex justify-between items-center mb-4 pb-3 border-b">
          <h3 class="text-xl font-bold text-gray-900">上傳音檔 / Lyrics（{{ currentChannelLabel }}）</h3>
          <button @click="closeUploadModal" class="text-gray-400 hover:text-gray-600 text-2xl leading-none">&times;</button>
        </div>

        <div class="flex gap-2 mb-4">
          <button
            type="button"
            @click="uploadMode = 'new'"
            :class="uploadMode === 'new' ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
            class="flex-1 py-2 px-3 rounded-lg text-sm font-semibold transition"
          >
            上傳新曲目
          </button>
          <button
            type="button"
            @click="uploadMode = 'existing'"
            :disabled="pc_playlist_all.length === 0"
            :class="uploadMode === 'existing' ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
            class="flex-1 py-2 px-3 rounded-lg text-sm font-semibold transition disabled:opacity-50"
          >
            為現有曲目補傳 / 更新 Lyrics
          </button>
        </div>

        <div class="space-y-4">
          <template v-if="uploadMode === 'new'">
            <div>
              <label class="block text-sm font-semibold text-gray-700 mb-1">音檔（必填，支援 .mp3 / .flac / .m4a / .wav / .ogg）</label>
              <input
                type="file"
                accept=".mp3,.flac,.m4a,.wav,.ogg,audio/*"
                @change="onAudioFileChange"
                class="block w-full text-sm text-gray-700 border border-gray-300 rounded-lg p-2 bg-gray-50"
              />
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-700 mb-1">曲目顯示名稱（選填，預設使用音檔名稱）</label>
              <input
                v-model="uploadTitle"
                type="text"
                placeholder="例如：2026-12-16 - BBC Learning English"
                class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
              />
            </div>
          </template>

          <template v-else>
            <div>
              <label class="block text-sm font-semibold text-gray-700 mb-1">選擇現有曲目</label>
              <select v-model="uploadExistingTrack" class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white">
                <option v-for="track in pc_playlist_all" :key="track" :value="track">
                  {{ getTrackTitle(track) }}
                </option>
              </select>
            </div>
          </template>

          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1">英文 Lyrics（選填，.lrc 格式）</label>
            <input
              type="file"
              accept=".lrc"
              @change="onEngLrcChange"
              class="block w-full text-sm text-gray-700 border border-gray-300 rounded-lg p-2 bg-gray-50"
            />
          </div>

          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1">中文 Lyrics（選填，.lrc 格式）</label>
            <input
              type="file"
              accept=".lrc"
              @change="onChLrcChange"
              class="block w-full text-sm text-gray-700 border border-gray-300 rounded-lg p-2 bg-gray-50"
            />
          </div>
        </div>

        <div class="flex justify-end gap-2 mt-6 pt-4 border-t">
          <button
            type="button"
            @click="closeUploadModal"
            class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-700 text-sm font-semibold"
          >
            取消
          </button>
          <button
            type="button"
            @click="submitUpload"
            :disabled="isUploading"
            class="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ isUploading ? '上傳中...' : '確認上傳' }}
          </button>
        </div>
      </div>
    </div>

    <footer />
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue';
import eng_lyricdisplay from '~/components/eng_lyricdisplay.vue';

const props = defineProps({
  initialFolder: {
    type: String,
    default: 'Lyrics_Daily'
  }
});

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const channels = ref([
  { folder: 'Lyrics_Daily', label: 'Daily' },
  { folder: 'Lyrics_BBC', label: 'BBC' }
]);
const currentFolder = ref(props.initialFolder || 'Lyrics_Daily');
const newChannelName = ref('');
const isAddingChannel = ref(false);
const lyricsRefreshKey = ref(0);

const currentChannelLabel = computed(() => {
  const found = channels.value.find((c) => c.folder === currentFolder.value);
  return found ? found.label : currentFolder.value;
});

const pc_playlist_all = ref([]);
const selectedTrack = ref('');
const loading = ref(true);
const error = ref(null);

useHead({ title: '閱讀聽力' });

// Upload Modal state
const showUploadModal = ref(false);
const uploadMode = ref('new');
const uploadTitle = ref('');
const uploadExistingTrack = ref('');
const uploadAudioFile = ref(null);
const uploadEngLrcFile = ref(null);
const uploadChLrcFile = ref(null);
const isUploading = ref(false);

// Audio player state
const audioPlayer = ref(null);
const isPlaying = ref(false);
const isLoading = ref(false);
const currentTime = ref(0);
const duration = ref(0);
const volume = ref(0.7);
const isMuted = ref(false);
const previousVolume = ref(0.7);
const autoPlayOnLoad = ref(false);

// Playback speed
const playbackRate = ref(1.0);
const availableRates = [0.75, 1.0, 1.25, 1.5, 2.0, 2.5];

// HLS.js instance
let hls = null;

// Play modes
const shuffleMode = ref(false);
const repeatMode = ref('none');

// Stream metadata
const currentStreamInfo = ref(null);
const loadingStreamTitle = ref(null);
let loadingTimer = null;
const LOADING_TIMEOUT = 15000;

// Sleep timer
const sleepDurations = [5, 10, 15, 20, 25, 30, 35, 40, 50, 60];
const activeSleepDuration = ref(null);
const sleepTimeRemaining = ref(null);
const sleepTimerId = ref(null);

const isPlayingLiveStream = computed(() => selectedTrack.value === 'LIVE_STREAM');

const currentTrackIndex = computed(() => {
  if (selectedTrack.value === 'LIVE_STREAM') return -1;
  return pc_playlist_all.value.findIndex((track) => track === selectedTrack.value);
});

const progressPercentage = computed(() => {
  return duration.value > 0 ? (currentTime.value / duration.value) * 100 : 0;
});

const getTrackDownloadUrl = (track) => {
  if (!track || !currentFolder.value) return '#';
  return `${apiBase}/english/lyrics/${encodeURIComponent(currentFolder.value)}/download?filename=${encodeURIComponent(track)}`;
};

const getTrackTitle = (fullPath) => {
  if (!fullPath) return '';
  const parts = fullPath.split('/');
  return parts.pop().replace(/\.(mp3|flac|m4a|wav|ogg)$/i, '');
};

const getTrackAlbum = (fullPath) => {
  if (!fullPath) return '';
  const parts = fullPath.split('/');
  return parts.length > 2 ? parts[parts.length - 2] : '';
};

const getTrackArtist = (fullPath) => {
  if (!fullPath) return '';
  const parts = fullPath.split('/');
  return parts.length > 2 ? parts[parts.length - 3] : '';
};

const trackTitle = computed(() => {
  if (selectedTrack.value === 'LIVE_STREAM' && currentStreamInfo.value) {
    return currentStreamInfo.value.title;
  }
  return getTrackTitle(selectedTrack.value);
});

const trackAlbum = computed(() => {
  if (selectedTrack.value === 'LIVE_STREAM') return '';
  return getTrackAlbum(selectedTrack.value);
});

const trackArtist = computed(() => {
  if (selectedTrack.value === 'LIVE_STREAM' && currentStreamInfo.value) {
    return currentStreamInfo.value.artist;
  }
  return getTrackArtist(selectedTrack.value);
});

const destroyHLS = () => {
  if (hls) {
    hls.destroy();
    hls = null;
  }
};

const fetchChannels = async () => {
  try {
    const res = await $fetch(`${apiBase}/english/lyrics/channels`);
    if (Array.isArray(res?.channels) && res.channels.length > 0) {
      channels.value = res.channels;
      if (!channels.value.some((c) => c.folder === currentFolder.value)) {
        currentFolder.value = channels.value[0].folder;
      }
    }
  } catch (err) {
    console.error('Failed to fetch lyrics channels:', err);
  }
};

const fetchChannelTracks = async (preferTrack = '', randomPick = false) => {
  loading.value = true;
  error.value = null;
  const token = localStorage.getItem('authToken');
  if (!token) {
    window.location.href = '/login';
    return;
  }

  try {
    const allFilesResponse = await $fetch(`${apiBase}/english/lyrics/${encodeURIComponent(currentFolder.value)}`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (Array.isArray(allFilesResponse)) {
      pc_playlist_all.value = allFilesResponse;
      if (pc_playlist_all.value.length > 0) {
        if (preferTrack && pc_playlist_all.value.includes(preferTrack)) {
          selectedTrack.value = preferTrack;
        } else if (randomPick) {
          const randomIndex = Math.floor(Math.random() * pc_playlist_all.value.length);
          selectedTrack.value = pc_playlist_all.value[randomIndex];
        } else {
          selectedTrack.value = pc_playlist_all.value[0];
        }
        autoPlayOnLoad.value = false;
      } else {
        selectedTrack.value = '';
      }
    } else {
      pc_playlist_all.value = [];
      selectedTrack.value = '';
    }
  } catch (err) {
    console.error('Error fetching channel tracks:', err);
    pc_playlist_all.value = [];
    selectedTrack.value = '';
    error.value = `Failed to fetch data: ${err.message || 'Unknown error'}`;
  } finally {
    loading.value = false;
  }
};

const selectChannel = async (folder) => {
  if (!folder || currentFolder.value === folder) return;
  if (audioPlayer.value) {
    audioPlayer.value.pause();
  }
  isPlaying.value = false;
  currentTime.value = 0;
  duration.value = 0;
  currentFolder.value = folder;
  await fetchChannelTracks('', false);
};

const addChannel = async () => {
  const name = newChannelName.value.trim();
  if (!name) {
    alert('請輸入頻道名稱');
    return;
  }
  const token = localStorage.getItem('authToken');
  if (!token) {
    window.location.href = '/login';
    return;
  }

  isAddingChannel.value = true;
  try {
    const res = await $fetch(`${apiBase}/english/lyrics/channels`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: { channel_name: name }
    });
    if (Array.isArray(res?.channels)) {
      channels.value = res.channels;
    }
    newChannelName.value = '';
    if (audioPlayer.value) {
      audioPlayer.value.pause();
    }
    isPlaying.value = false;
    currentTime.value = 0;
    duration.value = 0;
    currentFolder.value = res?.channel?.folder || name;
    await fetchChannelTracks('', false);
  } catch (err) {
    const detail = err?.data?.detail || err?.message || '新增頻道失敗';
    alert(detail);
  } finally {
    isAddingChannel.value = false;
  }
};

const renameCurrentChannel = async () => {
  if (!currentFolder.value) return;
  const input = prompt('請輸入新的頻道名稱：', currentChannelLabel.value);
  if (input === null) return;
  const newName = input.trim();
  if (!newName || newName === currentChannelLabel.value) return;

  const token = localStorage.getItem('authToken');
  if (!token) {
    window.location.href = '/login';
    return;
  }

  isAddingChannel.value = true;
  try {
    const res = await $fetch(`${apiBase}/english/lyrics/channels/${encodeURIComponent(currentFolder.value)}`, {
      method: 'PUT',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: { new_name: newName }
    });
    if (Array.isArray(res?.channels)) {
      channels.value = res.channels;
    }
    if (audioPlayer.value) {
      audioPlayer.value.pause();
    }
    isPlaying.value = false;
    currentFolder.value = res?.channel?.folder || newName;
    await fetchChannelTracks(selectedTrack.value, false);
    lyricsRefreshKey.value += 1;
  } catch (err) {
    const detail = err?.data?.detail || err?.message || '改名失敗';
    alert(detail);
  } finally {
    isAddingChannel.value = false;
  }
};

const deleteCurrentChannel = async () => {
  if (!currentFolder.value) return;
  if (!confirm(`確定要刪除「${currentChannelLabel.value}」頻道及其中的音檔與歌詞嗎？`)) return;

  const token = localStorage.getItem('authToken');
  if (!token) {
    window.location.href = '/login';
    return;
  }

  isAddingChannel.value = true;
  try {
    const res = await $fetch(`${apiBase}/english/lyrics/channels/${encodeURIComponent(currentFolder.value)}`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`
      }
    });
    if (Array.isArray(res?.channels)) {
      channels.value = res.channels;
    }
    if (audioPlayer.value) {
      audioPlayer.value.pause();
    }
    isPlaying.value = false;
    currentTime.value = 0;
    duration.value = 0;
    if (channels.value.length > 0) {
      currentFolder.value = channels.value[0].folder;
      await fetchChannelTracks('', false);
    } else {
      currentFolder.value = '';
      pc_playlist_all.value = [];
      selectedTrack.value = '';
    }
  } catch (err) {
    const detail = err?.data?.detail || err?.message || '刪除頻道失敗';
    alert(detail);
  } finally {
    isAddingChannel.value = false;
  }
};

// Upload modal handlers
const openUploadModal = () => {
  uploadMode.value = 'new';
  uploadTitle.value = '';
  uploadExistingTrack.value = selectedTrack.value || pc_playlist_all.value[0] || '';
  uploadAudioFile.value = null;
  uploadEngLrcFile.value = null;
  uploadChLrcFile.value = null;
  showUploadModal.value = true;
};

const closeUploadModal = () => {
  showUploadModal.value = false;
};

const onAudioFileChange = (e) => {
  uploadAudioFile.value = e.target.files?.[0] || null;
};

const onEngLrcChange = (e) => {
  uploadEngLrcFile.value = e.target.files?.[0] || null;
};

const onChLrcChange = (e) => {
  uploadChLrcFile.value = e.target.files?.[0] || null;
};

const submitUpload = async () => {
  const token = localStorage.getItem('authToken');
  if (!token) {
    window.location.href = '/login';
    return;
  }

  if (uploadMode.value === 'new' && !uploadAudioFile.value) {
    alert('請選擇要上傳的音檔');
    return;
  }
  if (uploadMode.value === 'existing') {
    if (!uploadExistingTrack.value) {
      alert('請選擇現有曲目');
      return;
    }
    if (!uploadEngLrcFile.value && !uploadChLrcFile.value) {
      alert('請至少選擇一個英文或中文 .lrc 檔案');
      return;
    }
  }

  const formData = new FormData();
  if (uploadMode.value === 'new') {
    formData.append('audio', uploadAudioFile.value);
    if (uploadTitle.value.trim()) {
      formData.append('title', uploadTitle.value.trim());
    }
  } else {
    formData.append('existing_track', uploadExistingTrack.value);
  }
  if (uploadEngLrcFile.value) {
    formData.append('eng_lrc', uploadEngLrcFile.value);
  }
  if (uploadChLrcFile.value) {
    formData.append('ch_lrc', uploadChLrcFile.value);
  }

  isUploading.value = true;
  try {
    const res = await $fetch(`${apiBase}/english/lyrics/${encodeURIComponent(currentFolder.value)}/upload`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
      body: formData
    });
    closeUploadModal();
    const targetTrack = res?.track || '';
    await fetchChannelTracks(targetTrack, false);
    lyricsRefreshKey.value += 1;
    alert('上傳成功！');
  } catch (err) {
    const detail = err?.data?.detail || err?.message || '上傳失敗';
    alert(detail);
  } finally {
    isUploading.value = false;
  }
};

onMounted(async () => {
  const token = localStorage.getItem('authToken');
  if (!token) {
    window.location.href = '/login';
    return;
  }
  await fetchChannels();
  await fetchChannelTracks('', true);
});

onBeforeUnmount(() => {
  destroyHLS();
  if (sleepTimerId.value) {
    clearInterval(sleepTimerId.value);
  }
});

watch(volume, (newVolume) => {
  if (audioPlayer.value) {
    audioPlayer.value.volume = newVolume;
    if (newVolume > 0 && isMuted.value) {
      isMuted.value = false;
    }
  }
});

watch(playbackRate, (newRate) => {
  if (audioPlayer.value) {
    audioPlayer.value.playbackRate = newRate;
  }
});

watch([selectedTrack, currentFolder], ([newTrack, folder]) => {
  if (!audioPlayer.value) return;
  destroyHLS();
  if (newTrack && newTrack !== 'LIVE_STREAM') {
    audioPlayer.value.src = `${apiBase}/static/assets/english/Lyrics/${encodeURIComponent(folder)}/${encodeURIComponent(newTrack)}`;
    audioPlayer.value.load();
  } else {
    audioPlayer.value.removeAttribute('src');
    audioPlayer.value.load();
  }
});

const playTrack = (track) => {
  selectedTrack.value = track;
  autoPlayOnLoad.value = true;
};

const handleCanPlay = () => {
  isLoading.value = false;
  clearTimeout(loadingTimer);
  loadingStreamTitle.value = null;
  if (autoPlayOnLoad.value) {
    autoPlayOnLoad.value = false;
    audioPlayer.value.play().then(() => {
      isPlaying.value = true;
    }).catch((err) => {
      console.error('Autoplay was prevented.', err);
      isPlaying.value = false;
    });
  }
};

const togglePlayPause = () => {
  if (!audioPlayer.value || (!audioPlayer.value.src && !hls)) return;
  if (isPlaying.value) {
    audioPlayer.value.pause();
    isPlaying.value = false;
  } else {
    audioPlayer.value.play().catch((err) => {
      console.error('Error playing audio:', err);
      isPlaying.value = false;
    });
    isPlaying.value = true;
  }
};

const onLoadedMetadata = () => {
  if (audioPlayer.value) {
    const newDuration = audioPlayer.value.duration;
    duration.value = isFinite(newDuration) ? newDuration : 0;
    audioPlayer.value.volume = volume.value;
    audioPlayer.value.playbackRate = playbackRate.value;
  }
};

const onTimeUpdate = () => {
  if (audioPlayer.value) {
    currentTime.value = audioPlayer.value.currentTime;
  }
};

const onTrackEnded = () => {
  isPlaying.value = false;
  if (selectedTrack.value === 'LIVE_STREAM') return;

  if (repeatMode.value === 'one') {
    audioPlayer.value.currentTime = 0;
    audioPlayer.value.play();
    isPlaying.value = true;
  } else if (repeatMode.value === 'all' || shuffleMode.value) {
    nextTrack(true);
  } else {
    const nextIndex = currentTrackIndex.value + 1;
    if (nextIndex < pc_playlist_all.value.length) {
      nextTrack(true);
    }
  }
};

const seekTo = (event) => {
  if (!audioPlayer.value || duration.value === 0) return;
  const rect = event.currentTarget.getBoundingClientRect();
  const percentage = (event.clientX - rect.left) / rect.width;
  audioPlayer.value.currentTime = percentage * duration.value;
};

const previousTrack = (shouldPlay = isPlaying.value) => {
  if (pc_playlist_all.value.length <= 1) return;
  destroyHLS();
  let newIndex;
  if (shuffleMode.value) {
    do {
      newIndex = Math.floor(Math.random() * pc_playlist_all.value.length);
    } while (newIndex === currentTrackIndex.value && pc_playlist_all.value.length > 1);
  } else {
    newIndex = currentTrackIndex.value - 1;
    if (newIndex < 0) {
      newIndex = repeatMode.value === 'all' ? pc_playlist_all.value.length - 1 : 0;
    }
  }
  selectedTrack.value = pc_playlist_all.value[newIndex];
  autoPlayOnLoad.value = shouldPlay;
};

const nextTrack = (shouldPlay = isPlaying.value) => {
  if (pc_playlist_all.value.length <= 1) return;
  destroyHLS();
  let newIndex;
  if (shuffleMode.value) {
    do {
      newIndex = Math.floor(Math.random() * pc_playlist_all.value.length);
    } while (newIndex === currentTrackIndex.value && pc_playlist_all.value.length > 1);
  } else {
    newIndex = currentTrackIndex.value + 1;
    if (newIndex >= pc_playlist_all.value.length) {
      newIndex = repeatMode.value === 'all' ? 0 : pc_playlist_all.value.length - 1;
    }
  }
  selectedTrack.value = pc_playlist_all.value[newIndex];
  autoPlayOnLoad.value = shouldPlay;
};

const updateVolume = () => {
  if (audioPlayer.value) {
    audioPlayer.value.volume = volume.value;
  }
};

const toggleMute = () => {
  if (isMuted.value) {
    volume.value = previousVolume.value;
    isMuted.value = false;
  } else {
    previousVolume.value = volume.value;
    volume.value = 0;
    isMuted.value = true;
  }
};

const toggleShuffle = () => {
  shuffleMode.value = !shuffleMode.value;
};

const toggleRepeat = () => {
  const modes = ['none', 'all', 'one'];
  const currentIndex = modes.indexOf(repeatMode.value);
  repeatMode.value = modes[(currentIndex + 1) % modes.length];
};

const togglePlaybackRate = () => {
  const currentIndex = availableRates.indexOf(playbackRate.value);
  const nextIndex = (currentIndex + 1) % availableRates.length;
  playbackRate.value = availableRates[nextIndex];
};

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
  sleepTimerId.value = setInterval(() => {
    if (sleepTimeRemaining.value > 0) {
      sleepTimeRemaining.value--;
    } else {
      if (audioPlayer.value) {
        audioPlayer.value.pause();
        isPlaying.value = false;
      }
      clearInterval(sleepTimerId.value);
      sleepTimerId.value = null;
      activeSleepDuration.value = null;
      sleepTimeRemaining.value = null;
    }
  }, 1000);
};

const formatTime = (seconds) => {
  if (isNaN(seconds) || seconds < 0) return '0:00';
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
};

const onAudioError = (event) => {
  console.error('Audio error:', event);
  isLoading.value = false;
  loadingStreamTitle.value = null;
  clearTimeout(loadingTimer);
  isPlaying.value = false;
  destroyHLS();
  if (selectedTrack.value) {
    alert('An error occurred while playing the track. It may be corrupted or unavailable.');
  }
};

const onCanPlayThrough = () => {};
</script>

<style scoped>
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
