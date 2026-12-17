<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen flex flex-col">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0 flex-grow">
      <div class="h-9" aria-hidden="true"></div>
      <div class="bg-white pt-4 px-8 pb-8 rounded-lg shadow-xl mb-8">
        <h1 class="text-3xl font-extrabold text-gray-900 mb-4">每日單字</h1>
        <EnglishCategoryBar group="vocabulary" />

      <div v-if="!isUserMode" class="mb-6 flex flex-wrap justify-between items-center gap-3">
        <div class="flex flex-wrap items-center gap-3">
          <label for="fileSelect" class="text-gray-700 font-semibold">單字組:</label>
          <select
            id="fileSelect"
            v-model="selectedFile"
            @change="loadVocabulary"
            class="border rounded px-4 py-2 bg-white shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option disabled value="">請選擇單字組</option>
            <option v-for="file in files" :key="file" :value="file">{{ file.replace('.json', '') }}</option>
          </select>
          <button
            @click="loadRandomFile"
            class="bg-blue-500 hover:bg-blue-600 text-white font-semibold py-2 px-4 rounded shadow-md transition duration-300"
          >
            下一組
          </button>
        </div>

        <div>
          <button
            @click="triggerImportCard"
            :disabled="importing"
            class="bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-semibold py-2 px-4 rounded shadow-md transition duration-300"
          >
            {{ importing ? '匯入中...' : '匯入 Card' }}
          </button>
          <input
            ref="fileInput"
            type="file"
            accept=".json,application/json"
            @change="handleImportCard"
            class="hidden"
          />
        </div>
      </div>

      <!-- 詞組語音說明上傳與播放列 -->
      <div
        v-if="!isUserMode && selectedFile"
        class="mb-6 bg-white rounded-xl shadow-sm border border-gray-200 px-4 py-3 flex flex-wrap items-center justify-between gap-3"
      >
        <div class="flex flex-wrap items-center gap-3 flex-1 min-w-0">
          <span class="text-sm font-semibold text-gray-700 whitespace-nowrap">
            詞組語音說明（{{ selectedFile.replace('.json', '') }}）：
          </span>
          <audio
            v-if="fullAudioUrl"
            :key="fullAudioUrl"
            controls
            preload="metadata"
            :src="fullAudioUrl"
            class="h-10 max-w-full flex-1 min-w-[220px]"
          ></audio>
          <span v-else class="text-sm text-gray-400 italic">尚未上傳語音檔</span>
        </div>

        <div class="flex items-center gap-2 shrink-0">
          <button
            @click="triggerUploadAudio"
            :disabled="uploadingAudio"
            class="bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-sm font-semibold py-1.5 px-3 rounded shadow-sm transition"
          >
            {{ uploadingAudio ? '上傳中...' : (fullAudioUrl ? '更換語音檔' : '上傳語音檔') }}
          </button>
          <button
            v-if="fullAudioUrl"
            @click="deleteCardAudio"
            :disabled="deletingAudio"
            class="bg-red-50 hover:bg-red-100 text-red-600 border border-red-200 disabled:opacity-50 text-sm font-semibold py-1.5 px-3 rounded transition"
          >
            {{ deletingAudio ? '刪除中...' : '刪除語音' }}
          </button>
          <input
            ref="audioInput"
            type="file"
            accept=".mp3,.m4a,.wav,.ogg,.aac,.webm,.flac,audio/*"
            @change="handleUploadAudio"
            class="hidden"
          />
          <input
            ref="wordAudioInput"
            type="file"
            accept=".mp3,.m4a,.wav,.ogg,.aac,.webm,.flac,audio/*"
            @change="handleUploadWordAudio"
            class="hidden"
          />
        </div>
      </div>

      <div v-if="loading" class="text-center py-10">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
        <p class="mt-4 text-gray-600">載入單字中...</p>
      </div>

      <div v-else-if="vocabulary.length > 0" class="space-y-6">
        <div
          v-for="(vocab, index) in vocabulary"
          :key="index"
          class="bg-white rounded-xl shadow-sm border border-gray-200 border-l-4 border-l-blue-500 p-6 transition-transform duration-300 hover:-translate-y-1 hover:shadow-md"
        >
          <div class="flex flex-wrap items-center justify-between gap-3 mb-2">
            <div class="flex flex-col md:flex-row md:items-baseline md:space-x-4">
              <h2 class="flex items-center text-3xl md:text-4xl font-bold text-blue-600">
                <a
                  v-if="vocab.dictionary_link"
                  :href="vocab.dictionary_link"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="hover:text-blue-600 transition-colors"
                >{{ vocab.word }}</a>
                <template v-else>{{ vocab.word }}</template>
                <button @click="toggleUserVocab(vocab)" class="ml-3 text-red-500 focus:outline-none hover:scale-110 transition-transform">
                  <svg v-if="isWordSaved(vocab.word)" xmlns="http://www.w3.org/2000/svg" class="h-8 w-8" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clip-rule="evenodd" />
                  </svg>
                  <svg v-else xmlns="http://www.w3.org/2000/svg" class="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                  </svg>
                </button>
              </h2>
              <span class="text-lg md:text-xl font-medium text-gray-500">{{ vocab.kk }}</span>
              <span class="text-base md:text-lg px-2 py-1 bg-blue-100 text-blue-800 rounded self-start md:self-auto">{{ vocab.part_of_speech }}</span>
            </div>

            <!-- 單字卡獨立語音控制 -->
            <div class="flex items-center gap-2 shrink-0">
              <button
                v-if="getWordAudioUrl(vocab)"
                @click="togglePlayWordAudio(vocab)"
                :class="playingWordKey === toWordKey(vocab.word) ? 'bg-blue-600 text-white border-blue-600' : 'bg-blue-50 hover:bg-blue-100 text-blue-700 border-blue-200'"
                class="border text-xs md:text-sm font-semibold py-1.5 px-3 rounded-full inline-flex items-center gap-1.5 transition"
                :title="playingWordKey === toWordKey(vocab.word) ? '停止播放' : '播放單字語音'"
              >
                <span v-if="playingWordKey === toWordKey(vocab.word)">■ 停止</span>
                <span v-else>▶ 播放語音</span>
              </button>
              <button
                v-if="!isUserMode"
                @click="triggerUploadWordAudio(vocab.word)"
                :disabled="uploadingWordKey === toWordKey(vocab.word)"
                class="bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 disabled:opacity-50 text-xs md:text-sm font-semibold py-1.5 px-3 rounded-full transition"
                :title="getWordAudioUrl(vocab) ? '更換單字語音檔' : '上傳單字語音檔'"
              >
                {{ uploadingWordKey === toWordKey(vocab.word) ? '上傳中...' : (getWordAudioUrl(vocab) ? '更換語音' : '上傳語音') }}
              </button>
              <button
                v-if="!isUserMode && getWordAudioUrl(vocab)"
                @click="deleteWordAudio(vocab.word)"
                :disabled="deletingWordKey === toWordKey(vocab.word)"
                class="text-gray-400 hover:text-red-600 disabled:opacity-50 p-1.5 rounded transition"
                title="刪除此單字語音"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          </div>

          <div class="mt-4 space-y-3">
            <p class="text-gray-700 text-lg md:text-xl"><span class="font-semibold">Definition:</span> {{ vocab.english_definition }}</p>
            <p class="text-gray-700 text-lg md:text-xl"><span class="font-semibold">中文:</span> {{ vocab.chinese_meaning }}</p>
            <p v-if="vocab.synonyms && vocab.synonyms.length" class="text-gray-700 text-lg md:text-xl">
              <span class="font-semibold">Synonyms: </span>
              <span v-for="(word, i) in getWordsArray(vocab.synonyms)" :key="'syn-' + i">
                <a :href="getCambridgeLink(word)" target="_blank" rel="noopener noreferrer" class="text-blue-600 hover:underline hover:text-blue-800">{{ word }}</a><span v-if="i < getWordsArray(vocab.synonyms).length - 1">, </span>
              </span>
            </p>
            <p v-if="vocab.antonyms && vocab.antonyms.length" class="text-gray-700 text-lg md:text-xl">
              <span class="font-semibold">Antonyms: </span>
              <span v-for="(word, i) in getWordsArray(vocab.antonyms)" :key="'ant-' + i">
                <a :href="getCambridgeLink(word)" target="_blank" rel="noopener noreferrer" class="text-blue-600 hover:underline hover:text-blue-800">{{ word }}</a><span v-if="i < getWordsArray(vocab.antonyms).length - 1">, </span>
              </span>
            </p>

            <div class="mt-5 bg-gray-50 p-5 rounded-lg border border-gray-100">
              <p class="text-gray-800 text-xl md:text-2xl italic mb-3">"{{ vocab.example_sentence }}"</p>
              <p v-if="vocab.example_translation" class="text-gray-600 text-lg md:text-xl">{{ vocab.example_translation }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="text-center py-10 text-gray-500">
        {{ isUserMode ? '尚未收藏任何單字。' : '請選擇一個單字組以檢視單字。' }}
      </div>
      </div>
    </main>
    <footer />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue';
import { useNuxtApp } from '#app';

const props = defineProps({
  vocabType: {
    type: String,
    required: true
  },
  title: {
    type: String,
    default: ''
  }
});

const isUserMode = computed(() => props.vocabType === 'user');

const { $axios } = useNuxtApp();
const apiBase = useRuntimeConfig().public.apiBase;

const files = ref([]);
const selectedFile = ref('');
const vocabulary = ref([]);
const loading = ref(true);

useHead({ title: '每日單字' });
const importing = ref(false);
const fileInput = ref(null);
const audioInput = ref(null);
const wordAudioInput = ref(null);
const audioUrl = ref('');
const wordAudios = ref({});
const uploadingAudio = ref(false);
const deletingAudio = ref(false);
const uploadTargetWord = ref('');
const uploadingWordKey = ref('');
const deletingWordKey = ref('');
const playingWordKey = ref('');
let wordAudioPlayer = null;
const savedVocabulary = ref(new Set());

const resolveFullUrl = (path) => {
  if (!path) return '';
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path;
  }
  const base = String(apiBase || '').replace(/\/+$/, '');
  return `${base}${path}`;
};

const fullAudioUrl = computed(() => resolveFullUrl(audioUrl.value));

const toWordKey = (word) => {
  return String(word || '').trim().toLowerCase().replace(/[^a-z0-9_-]+/g, '_').replace(/^_+|_+$/g, '');
};

const getWordAudioUrl = (vocabOrWord) => {
  if (typeof vocabOrWord === 'object' && vocabOrWord !== null) {
    if (isUserMode.value) {
      return resolveFullUrl(vocabOrWord.audio_url);
    }
    const key = toWordKey(vocabOrWord.word);
    const raw = key ? wordAudios.value[key] : '';
    return raw ? resolveFullUrl(raw) : '';
  }
  const key = toWordKey(vocabOrWord);
  const raw = key ? wordAudios.value[key] : '';
  return raw ? resolveFullUrl(raw) : '';
};

const getWordsArray = (words) => {
  if (!words) return [];
  if (Array.isArray(words)) return words.map(w => w.trim());
  return words.split(',').map(w => w.trim());
};

const getCambridgeLink = (word) => {
  return `https://dictionary.cambridge.org/us/dictionary/english/${word.replace(/\s+/g, '-')}`;
};

const fetchUserVocabulary = async () => {
  if (isUserMode.value) {
    loading.value = true;
  }
  try {
    const response = await $axios.get('/english/vocabulary/user');
    const list = Array.isArray(response.data) ? response.data : [];
    const words = list.map(v => v.word);
    savedVocabulary.value = new Set(words);
    if (isUserMode.value) {
      vocabulary.value = list;
    }
  } catch (error) {
    console.error('Failed to fetch user vocabulary:', error);
  } finally {
    if (isUserMode.value) {
      loading.value = false;
    }
  }
};

const isWordSaved = (word) => {
  return savedVocabulary.value.has(word);
};

const toggleUserVocab = async (vocab) => {
  try {
    const payload = {
      ...vocab,
      source_type: props.vocabType,
      source_card: selectedFile.value || ''
    };
    const response = await $axios.post('/english/vocabulary/user', payload);
    if (response.data.added) {
      savedVocabulary.value.add(vocab.word);
    } else {
      savedVocabulary.value.delete(vocab.word);
    }
  } catch (error) {
    console.error('Failed to toggle vocabulary:', error);
  }
};

const fetchFiles = async (selectFilename = '') => {
  try {
    const response = await $axios.get(`/english/vocabulary/${props.vocabType}/list`);
    if (response.data && response.data.files) {
      files.value = response.data.files.sort().reverse();
      if (files.value.length > 0) {
        if (selectFilename && files.value.includes(selectFilename)) {
          selectedFile.value = selectFilename;
        } else {
          const randomIndex = Math.floor(Math.random() * files.value.length);
          selectedFile.value = files.value[randomIndex];
        }
        await loadVocabulary();
      }
    }
  } catch (error) {
    console.error('Failed to fetch vocabulary files:', error);
  }
};

const loadRandomFile = () => {
  if (files.value.length > 0) {
    const randomIndex = Math.floor(Math.random() * files.value.length);
    selectedFile.value = files.value[randomIndex];
    loadVocabulary();
  }
};

const stopWordAudio = () => {
  if (wordAudioPlayer) {
    wordAudioPlayer.pause();
    wordAudioPlayer.currentTime = 0;
    wordAudioPlayer = null;
  }
  playingWordKey.value = '';
};

const togglePlayWordAudio = (vocab) => {
  const word = typeof vocab === 'object' && vocab !== null ? vocab.word : vocab;
  const key = toWordKey(word);
  const url = getWordAudioUrl(vocab);
  if (!key || !url) return;

  if (playingWordKey.value === key) {
    stopWordAudio();
    return;
  }

  stopWordAudio();
  const audio = new Audio(url);
  wordAudioPlayer = audio;
  playingWordKey.value = key;
  audio.addEventListener('ended', () => {
    if (wordAudioPlayer === audio) {
      playingWordKey.value = '';
      wordAudioPlayer = null;
    }
  });
  audio.addEventListener('error', () => {
    if (wordAudioPlayer === audio) {
      playingWordKey.value = '';
      wordAudioPlayer = null;
    }
    alert('播放語音失敗');
  });
  audio.play().catch((err) => {
    console.error('Audio play failed:', err);
    stopWordAudio();
  });
};

const fetchCardAudio = async () => {
  if (!selectedFile.value) {
    audioUrl.value = '';
    wordAudios.value = {};
    return;
  }
  try {
    const res = await $axios.get(`/english/vocabulary/${props.vocabType}/audio`, {
      params: { card: selectedFile.value }
    });
    audioUrl.value = res.data?.has_audio ? (res.data.audio_url || '') : '';
    wordAudios.value = res.data?.word_audios && typeof res.data.word_audios === 'object'
      ? res.data.word_audios
      : {};
  } catch (error) {
    console.error('Failed to fetch card audio:', error);
    audioUrl.value = '';
    wordAudios.value = {};
  }
};

const loadVocabulary = async () => {
  if (!selectedFile.value) return;

  stopWordAudio();
  loading.value = true;
  audioUrl.value = '';
  wordAudios.value = {};
  try {
    const [vocabRes] = await Promise.all([
      $axios.get(`/static/assets/english/Vocabulary/${props.vocabType}/${selectedFile.value}`),
      fetchCardAudio()
    ]);
    vocabulary.value = vocabRes.data;
  } catch (error) {
    console.error('Failed to load vocabulary data:', error);
    vocabulary.value = [];
  } finally {
    loading.value = false;
  }
};

const triggerUploadWordAudio = (word) => {
  uploadTargetWord.value = word;
  if (wordAudioInput.value) {
    wordAudioInput.value.click();
  }
};

const handleUploadWordAudio = async (event) => {
  const file = event.target.files?.[0];
  const word = uploadTargetWord.value;
  if (!file || !selectedFile.value || !word) return;

  const key = toWordKey(word);
  uploadingWordKey.value = key;
  try {
    const formData = new FormData();
    formData.append('file', file);
    const token = localStorage.getItem('authToken');
    const headers = { 'Content-Type': 'multipart/form-data' };
    if (token) headers.Authorization = `Bearer ${token}`;

    const res = await $axios.post(`/english/vocabulary/${props.vocabType}/audio`, formData, {
      params: { card: selectedFile.value, word },
      headers
    });
    const resKey = res.data?.word_key || key;
    if (res.data?.audio_url) {
      wordAudios.value = { ...wordAudios.value, [resKey]: res.data.audio_url };
    }
    if (playingWordKey.value === resKey) {
      stopWordAudio();
    }
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '單字語音檔上傳失敗';
    alert(detail);
  } finally {
    uploadingWordKey.value = '';
    uploadTargetWord.value = '';
    event.target.value = null;
  }
};

const deleteWordAudio = async (word) => {
  const key = toWordKey(word);
  if (!selectedFile.value || !key || !wordAudios.value[key]) return;
  if (!confirm(`確定要刪除單字「${word}」的語音嗎？`)) return;

  deletingWordKey.value = key;
  try {
    const token = localStorage.getItem('authToken');
    const headers = {};
    if (token) headers.Authorization = `Bearer ${token}`;
    await $axios.delete(`/english/vocabulary/${props.vocabType}/audio`, {
      params: { card: selectedFile.value, word },
      headers
    });
    const next = { ...wordAudios.value };
    delete next[key];
    wordAudios.value = next;
    if (playingWordKey.value === key) {
      stopWordAudio();
    }
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '刪除單字語音失敗';
    alert(detail);
  } finally {
    deletingWordKey.value = '';
  }
};

const triggerUploadAudio = () => {
  if (audioInput.value) {
    audioInput.value.click();
  }
};

const handleUploadAudio = async (event) => {
  const file = event.target.files?.[0];
  if (!file || !selectedFile.value) return;

  uploadingAudio.value = true;
  try {
    const formData = new FormData();
    formData.append('file', file);
    const token = localStorage.getItem('authToken');
    const headers = { 'Content-Type': 'multipart/form-data' };
    if (token) headers.Authorization = `Bearer ${token}`;

    const res = await $axios.post(`/english/vocabulary/${props.vocabType}/audio`, formData, {
      params: { card: selectedFile.value },
      headers
    });
    audioUrl.value = res.data?.audio_url || '';
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '語音檔上傳失敗';
    alert(detail);
  } finally {
    uploadingAudio.value = false;
    event.target.value = null;
  }
};

const deleteCardAudio = async () => {
  if (!selectedFile.value || !fullAudioUrl.value) return;
  if (!confirm(`確定要刪除 ${selectedFile.value.replace('.json', '')} 的語音說明嗎？`)) return;

  deletingAudio.value = true;
  try {
    const token = localStorage.getItem('authToken');
    const headers = {};
    if (token) headers.Authorization = `Bearer ${token}`;
    await $axios.delete(`/english/vocabulary/${props.vocabType}/audio`, {
      params: { card: selectedFile.value },
      headers
    });
    audioUrl.value = '';
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '刪除語音失敗';
    alert(detail);
  } finally {
    deletingAudio.value = false;
  }
};

const triggerImportCard = () => {
  if (fileInput.value) {
    fileInput.value.click();
  }
};

const handleImportCard = async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;

  importing.value = true;
  try {
    const formData = new FormData();
    formData.append('file', file);
    const token = localStorage.getItem('authToken');
    const headers = { 'Content-Type': 'multipart/form-data' };
    if (token) headers.Authorization = `Bearer ${token}`;

    const res = await $axios.post(`/english/vocabulary/${props.vocabType}/import`, formData, { headers });
    const newFilename = res.data?.filename || '';
    const count = res.data?.count || 0;
    alert(`匯入成功：${newFilename}（共 ${count} 個單字）`);
    await fetchFiles(newFilename);
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '匯入失敗，請確認 JSON 格式是否正確';
    alert(detail);
  } finally {
    importing.value = false;
    event.target.value = null;
  }
};

const initBoard = async () => {
  stopWordAudio();
  files.value = [];
  selectedFile.value = '';
  vocabulary.value = [];
  audioUrl.value = '';
  wordAudios.value = {};
  await fetchUserVocabulary();
  if (!isUserMode.value) {
    await fetchFiles();
  }
};

watch(() => props.vocabType, () => {
  initBoard();
});

onMounted(() => {
  initBoard();
});

onBeforeUnmount(() => {
  stopWordAudio();
});
</script>
