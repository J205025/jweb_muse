<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen dark:bg-gray-900">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0">
      <div class="h-9" aria-hidden="true"></div>
      <div class="bg-white pt-4 px-8 pb-8 rounded-lg shadow-xl dark:bg-gray-800">
        <h1 class="text-3xl font-extrabold text-gray-900 dark:text-white mb-4">財經摘要</h1>
        <div class="flex flex-wrap justify-between items-center gap-3 mb-6 pb-4 border-b border-gray-200 dark:border-gray-700">
          <div class="flex flex-wrap gap-2">
            <button
              v-for="ch in channels"
              :key="ch"
              @click="selectChannel(ch)"
              :class="selectedChannel === ch ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300 dark:bg-gray-700 dark:text-gray-200 dark:hover:bg-gray-600'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold transition"
            >
              {{ ch }}
            </button>
          </div>
          <div class="flex gap-2 items-center">
            <input
              v-model="newChannelName"
              type="text"
              placeholder="新頻道名稱"
              @keyup.enter="addChannel"
              class="border rounded px-2 py-1 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white"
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
        <div class="flex flex-wrap justify-between items-center gap-3 mb-6">
          <h2 class="text-2xl font-bold text-gray-800 dark:text-white">{{ selectedChannel }}</h2>
          <div>
            <button
              @click="triggerImportMemo"
              :disabled="isImporting"
              class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-semibold rounded-lg shadow-md transition"
            >
              {{ isImporting ? '匯入中...' : '加入摘要' }}
            </button>
            <input
              ref="fileInput"
              type="file"
              accept=".json,application/json"
              @change="handleImportMemo"
              class="hidden"
            />
          </div>
        </div>
        
        <div class="mb-6">
          <label for="memoSelect" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">選擇日期 / Select Date:</label>
          <select 
            id="memoSelect" 
            v-model="selectedFileName" 
            @change="fetchMemoContent"
            class="block w-full px-4 py-2 bg-gray-50 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white"
          >
            <option v-for="file in memoFiles" :key="file" :value="file">
              {{ formatFileName(file) }}
            </option>
          </select>
        </div>

        <div v-if="isLoading" class="text-center py-4">
          <p class="text-gray-600 dark:text-gray-400">Loading...</p>
        </div>
        <div v-else-if="errorMessage" class="text-center py-4">
          <p class="text-red-500">{{ errorMessage }}</p>
        </div>
        <div v-else-if="memoFiles.length === 0" class="text-center py-8 text-gray-500 dark:text-gray-400 bg-gray-50 dark:bg-gray-900 rounded-lg border border-dashed border-gray-300 dark:border-gray-700">
          此頻道尚無摘要，可點選右上方「加入摘要」匯入 .json 檔案。
        </div>
        <div v-else class="prose max-w-none dark:prose-invert">
          <pre class="whitespace-pre-wrap font-sans text-gray-800 dark:text-gray-200 bg-gray-50 dark:bg-gray-900 p-6 rounded-lg border border-gray-200 dark:border-gray-700 leading-relaxed">{{ memoContent }}</pre>
        </div>
      </div>
    </main>
    <footer />
  </div>
</template>

<script setup>
useHead({ title: '財經摘要' });
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import navbar from '~/components/navbar.vue';
import footer from '~/components/footer.vue';

const router = useRouter();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase || '';

const channels = ref(['財富汪得福']);
const selectedChannel = ref('財富汪得福');
const newChannelName = ref('');
const isAddingChannel = ref(false);
const memoFiles = ref([]);
const selectedFileName = ref('');
const memoContent = ref('');
const isLoading = ref(false);
const isImporting = ref(false);
const errorMessage = ref('');
const fileInput = ref(null);

const formatFileName = (fileName) => {
  return fileName.replace(/\.(md|json)$/i, '').replace('_summary', '');
};

const formatMemoData = (data) => {
  if (typeof data === 'string') return data;
  if (data && typeof data === 'object' && !Array.isArray(data)) {
    const textBody = data.content || data.summary || data.text;
    if (typeof textBody === 'string') {
      const headerParts = [];
      if (data.title) headerParts.push(`# ${data.title}`);
      if (data.date) headerParts.push(`Date: ${data.date}`);
      return headerParts.length > 0 ? `${headerParts.join('\n')}\n\n${textBody}` : textBody;
    }
  }
  return JSON.stringify(data, null, 2);
};

const fetchChannels = async () => {
  try {
    const { $axios } = useNuxtApp();
    const response = await $axios.get('/api/twstock_memos');
    if (Array.isArray(response.data?.channels) && response.data.channels.length > 0) {
      channels.value = response.data.channels;
      if (!channels.value.includes(selectedChannel.value)) {
        selectedChannel.value = channels.value[0];
      }
    }
  } catch (error) {
    console.error('Failed to fetch memo channels:', error);
  }
};

const selectChannel = async (channelName) => {
  if (!channelName || selectedChannel.value === channelName) return;
  selectedChannel.value = channelName;
  await fetchFiles();
};

const addChannel = async () => {
  const name = newChannelName.value.trim();
  if (!name) {
    alert('請輸入頻道名稱');
    return;
  }
  isAddingChannel.value = true;
  try {
    const { $axios } = useNuxtApp();
    const res = await $axios.post('/api/twstock_memos/channels', { channel_name: name });
    if (Array.isArray(res.data?.channels)) {
      channels.value = res.data.channels;
    } else if (!channels.value.includes(name)) {
      channels.value.push(name);
    }
    newChannelName.value = '';
    selectedChannel.value = name;
    await fetchFiles();
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '新增頻道失敗';
    alert(detail);
  } finally {
    isAddingChannel.value = false;
  }
};

const fetchFiles = async (selectFilename = '') => {
  errorMessage.value = '';
  try {
    const { $axios } = useNuxtApp();
    const response = await $axios.get(`/api/twstock_memos/${encodeURIComponent(selectedChannel.value)}`);
    if (response.data && response.data.files && response.data.files.length > 0) {
      memoFiles.value = response.data.files;
      if (selectFilename && response.data.files.includes(selectFilename)) {
        selectedFileName.value = selectFilename;
      } else {
        selectedFileName.value = response.data.files[0];
      }
      await fetchMemoContent();
    } else {
      memoFiles.value = [];
      selectedFileName.value = '';
      memoContent.value = '';
    }
  } catch (error) {
    console.error('Failed to fetch memo files:', error);
    memoFiles.value = [];
    selectedFileName.value = '';
    memoContent.value = '';
    errorMessage.value = 'Failed to load summary list.';
  }
};

const fetchMemoContent = async () => {
  if (!selectedFileName.value) return;
  isLoading.value = true;
  errorMessage.value = '';
  try {
    const { $axios } = useNuxtApp();
    const response = await $axios.get(
      `/api/twstock_memos/${encodeURIComponent(selectedChannel.value)}/content`,
      { params: { filename: selectedFileName.value } }
    );
    memoContent.value = formatMemoData(response.data);
  } catch (error) {
    console.error('Failed to fetch memo content:', error);
    errorMessage.value = 'Failed to load summary content.';
    memoContent.value = '';
  } finally {
    isLoading.value = false;
  }
};

const triggerImportMemo = () => {
  if (fileInput.value) {
    fileInput.value.click();
  }
};

const handleImportMemo = async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;

  isImporting.value = true;
  try {
    const { $axios } = useNuxtApp();
    const formData = new FormData();
    formData.append('file', file);
    const token = localStorage.getItem('authToken');
    const headers = { 'Content-Type': 'multipart/form-data' };
    if (token) headers.Authorization = `Bearer ${token}`;

    const res = await $axios.post(
      `/api/twstock_memos/${encodeURIComponent(selectedChannel.value)}/import`,
      formData,
      { headers }
    );
    const newFilename = res.data?.filename || '';
    alert(`成功匯入摘要：${newFilename}`);
    await fetchFiles(newFilename);
  } catch (error) {
    const detail = error?.response?.data?.detail || error?.message || '匯入摘要失敗';
    alert(detail);
  } finally {
    isImporting.value = false;
    event.target.value = null;
  }
};

onMounted(async () => {
  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    router.push('/login');
    return;
  }
  await fetchChannels();
  await fetchFiles();
});
</script>

<style scoped>
.prose pre {
  font-family: inherit;
}
</style>
