<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen dark:bg-gray-900">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0">
      <div class="h-9" aria-hidden="true"></div>
      <div class="bg-white pt-4 px-8 pb-8 rounded-lg shadow-xl mb-8">
        <h1 class="text-3xl font-extrabold text-gray-900 mb-4">最新播客</h1>

        <!-- 頻道切換列 + 改名/刪除 + 加入頻道 -->
        <div class="flex flex-wrap justify-between items-center gap-3 mb-6 pb-4 border-b border-gray-200">
          <div class="flex flex-wrap items-center gap-2">
            <button
              v-for="ch in podcastChannels"
              :key="ch.id"
              @click="selectPodcastChannel(ch)"
              :class="activeFeedUrl === ch.url ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
              class="px-3 py-1.5 rounded-full text-sm font-semibold"
            >
              {{ ch.label }}
            </button>

            <template v-if="activeChannel">
              <button
                type="button"
                @click="renameActiveChannel"
                :disabled="isMutatingChannel"
                class="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 hover:bg-amber-200 text-amber-800 transition disabled:opacity-50"
                title="為目前頻道改名"
              >
                改名
              </button>
              <button
                type="button"
                @click="deleteActiveChannel"
                :disabled="isMutatingChannel"
                class="px-2.5 py-1 rounded-full text-xs font-semibold bg-red-100 hover:bg-red-200 text-red-700 transition disabled:opacity-50"
                title="刪除目前頻道"
              >
                刪除
              </button>
            </template>
          </div>

          <div class="flex flex-wrap gap-2 items-center">
            <input
              v-model="newChannelLabel"
              type="text"
              placeholder="頻道名稱"
              class="border rounded px-2 py-1 text-sm w-28"
            />
            <input
              v-model="newChannelUrl"
              type="url"
              placeholder="Podcast RSS URL"
              @keyup.enter="addPodcastChannel"
              class="border rounded px-2 py-1 text-sm w-56"
            />
            <button
              type="button"
              @click="addPodcastChannel"
              :disabled="isMutatingChannel"
              class="bg-green-500 hover:bg-green-600 disabled:opacity-50 text-white px-3 py-1 rounded text-sm font-bold"
            >
              加入頻道
            </button>
          </div>
        </div>

      <div v-if="channelsLoading || pending" class="text-center py-8 text-gray-500">載入中...</div>
      <div v-else-if="podcastChannels.length === 0" class="text-center py-8 text-gray-500">
        目前尚無播客頻道，請於右上方輸入頻道名稱與 Podcast RSS URL 新增頻道。
      </div>
      <div v-else-if="error" class="text-center text-red-500">載入失敗：{{ error.message }}</div>
      <div v-else-if="podcastData && podcastData.feed_info">
        <div class="mb-8 text-center">
          <img
            v-if="podcastData.feed_info.image"
            :src="podcastData.feed_info.image"
            :alt="podcastData.feed_info.title"
            class="mx-auto h-48 w-48 object-cover rounded-lg shadow-md mb-4"
          />
          <h1 class="text-4xl font-bold text-gray-800 mb-2">{{ podcastData.feed_info.title }}</h1>
          <p class="text-lg text-gray-600 mb-4">{{ podcastData.feed_info.description }}</p>
          <a
            v-if="podcastData.feed_info.link"
            :href="podcastData.feed_info.link"
            target="_blank"
            rel="noopener noreferrer"
            class="text-blue-500 hover:underline"
          >
            Visit Podcast Website
          </a>
        </div>

        <h2 class="text-3xl font-bold text-gray-800 mb-6 border-b pb-2">Episodes</h2>
        <div class="space-y-6">
          <div
            v-for="episode in podcastData.episodes"
            :key="episode.id"
            class="bg-gray-50 border border-gray-200 p-6 rounded-lg hover:shadow-md transition-shadow duration-200"
          >
            <h3 class="text-2xl font-semibold text-gray-700 mb-2">{{ episode.title }}</h3>
            <p class="text-gray-500 text-sm mb-3">Published: {{ formatDate(episode.published) }}</p>
            <div v-if="episode.summary" class="text-gray-700 mb-4" v-html="episode.summary"></div>
            <div v-else-if="episode.description" class="text-gray-700 mb-4" v-html="episode.description"></div>

            <div v-if="episode.image" class="mb-4">
              <img :src="episode.image" :alt="episode.title" class="max-w-xs h-auto rounded-md shadow-sm" />
            </div>

            <div v-if="episode.audio_url" class="mb-4">
              <podcastPlayer :episode="episode" :playing-info="playingInfo" @play="handlePlay" />
            </div>

            <div class="flex flex-wrap items-center justify-between gap-3 text-gray-600">
              <div class="flex items-center space-x-4">
                <span v-if="episode.duration">Duration: {{ formatDuration(episode.duration) }}</span>
                <a
                  v-if="episode.link"
                  :href="episode.link"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="text-blue-500 hover:underline"
                >
                  Show Notes
                </a>
              </div>

              <div v-if="episode.audio_url" class="flex flex-wrap items-center gap-2">
                <select
                  v-model="targetLyricsFolder"
                  class="border border-gray-300 rounded-lg px-2 py-1 text-xs bg-white text-gray-700"
                >
                  <option v-for="ch in lyricsChannels" :key="ch.folder" :value="ch.folder">
                    {{ ch.label }}
                  </option>
                </select>
                <button
                  type="button"
                  @click="saveToLyrics(episode)"
                  :disabled="savingEpisodeId === episode.id"
                  class="bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-semibold px-3 py-1.5 rounded-lg transition"
                >
                  {{ savingEpisodeId === episode.id ? '下載收錄中...' : (savedEpisodeIds[episode.id] ? '✓ 已收錄至閱讀聽力' : '收錄至閱讀聽力') }}
                </button>
                <a
                  :href="getPodcastDownloadUrl(episode)"
                  class="bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold px-3 py-1.5 rounded-lg transition"
                >
                  下載音檔
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-else class="text-center text-gray-500">No podcast data available.</div>
      </div>
    </main>
    <footer />
  </div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import { ref, computed, watch, onMounted } from 'vue';
import { useRuntimeConfig } from '#app';
import navbar from '~/components/navbar.vue';
import footer from '~/components/footer.vue';
import podcastPlayer from '~/components/podcastPlayer.vue';

interface Episode {
  id: string;
  title: string;
  published: string;
  link: string;
  description: string;
  summary: string;
  image: string;
  audio_url: string;
  audio_length: string;
  audio_type: string;
  duration: string;
}

interface FeedInfo {
  title: string;
  link: string;
  description: string;
  image: string;
}

interface PodcastData {
  feed_info: FeedInfo;
  episodes: Episode[];
}

interface PodcastChannel {
  id: string;
  label: string;
  url: string;
}

const route = useRoute();
const router = useRouter();
const config = useRuntimeConfig();

const podcastChannels = ref<PodcastChannel[]>([]);
const channelsLoading = ref(true);

useHead({ title: '最新播客' });
const activeFeedUrl = ref<string>(
  route.params.feedUrl ? decodeURIComponent(String(route.params.feedUrl)) : ''
);
const newChannelLabel = ref('');
const newChannelUrl = ref('');
const isMutatingChannel = ref(false);

const activeChannel = computed(() =>
  podcastChannels.value.find((ch) => ch.url === activeFeedUrl.value) || null
);

const podcastData = ref<PodcastData | null>(null);
const pending = ref(false);
const error = ref<Error | null>(null);

const fetchPodcastFeed = async (feedUrl: string) => {
  if (!feedUrl) {
    podcastData.value = null;
    return;
  }
  pending.value = true;
  error.value = null;
  try {
    const response = await fetch(
      `${config.public.apiBase}/api/podcast_feed?feed_url=${encodeURIComponent(feedUrl)}&limit=3`
    );
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    podcastData.value = await response.json();
  } catch (err: any) {
    error.value = err instanceof Error ? err : new Error(String(err));
    podcastData.value = null;
  } finally {
    pending.value = false;
  }
};

const fetchPodcastChannels = async () => {
  channelsLoading.value = true;
  try {
    const res = await fetch(`${config.public.apiBase}/api/podcast_channels`);
    if (res.ok) {
      const json = await res.json();
      if (Array.isArray(json?.channels)) {
        podcastChannels.value = json.channels;
      }
    }
  } catch (e) {
    console.error('Failed to fetch podcast channels:', e);
  } finally {
    channelsLoading.value = false;
  }
};

const selectPodcastChannel = async (ch: PodcastChannel) => {
  if (!ch?.url) return;
  activeFeedUrl.value = ch.url;
  playingInfo.value = { episodeId: null, player: null };
  router.replace(`/english/podcast/${encodeURIComponent(ch.url)}`);
  await fetchPodcastFeed(ch.url);
};

const addPodcastChannel = async () => {
  const label = newChannelLabel.value.trim();
  const url = newChannelUrl.value.trim();
  if (!label || !url) {
    alert('請輸入頻道名稱與 Podcast RSS URL');
    return;
  }
  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    router.push('/login');
    return;
  }

  isMutatingChannel.value = true;
  try {
    const res = await fetch(`${config.public.apiBase}/api/podcast_channels`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ label, url })
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(json?.detail || `HTTP ${res.status}`);
    }
    if (Array.isArray(json?.channels)) {
      podcastChannels.value = json.channels;
    }
    newChannelLabel.value = '';
    newChannelUrl.value = '';
    if (json?.channel) {
      await selectPodcastChannel(json.channel);
    }
  } catch (err: any) {
    alert(err?.message || '新增頻道失敗');
  } finally {
    isMutatingChannel.value = false;
  }
};

const renameActiveChannel = async () => {
  const target = activeChannel.value;
  if (!target) return;
  const input = prompt('請輸入新的頻道名稱：', target.label);
  if (input === null) return;
  const newLabel = input.trim();
  if (!newLabel || newLabel === target.label) return;

  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    router.push('/login');
    return;
  }

  isMutatingChannel.value = true;
  try {
    const res = await fetch(`${config.public.apiBase}/api/podcast_channels/${encodeURIComponent(target.id)}`, {
      method: 'PUT',
      headers: {
        Authorization: `Bearer ${authToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ label: newLabel })
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(json?.detail || `HTTP ${res.status}`);
    }
    if (Array.isArray(json?.channels)) {
      podcastChannels.value = json.channels;
    }
  } catch (err: any) {
    alert(err?.message || '改名失敗');
  } finally {
    isMutatingChannel.value = false;
  }
};

const deleteActiveChannel = async () => {
  const target = activeChannel.value;
  if (!target) return;
  if (!confirm(`確定要刪除「${target.label}」頻道嗎？`)) return;

  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    router.push('/login');
    return;
  }

  isMutatingChannel.value = true;
  try {
    const res = await fetch(`${config.public.apiBase}/api/podcast_channels/${encodeURIComponent(target.id)}`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${authToken}`
      }
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(json?.detail || `HTTP ${res.status}`);
    }
    if (Array.isArray(json?.channels)) {
      podcastChannels.value = json.channels;
    }
    if (podcastChannels.value.length > 0) {
      await selectPodcastChannel(podcastChannels.value[0]);
    } else {
      activeFeedUrl.value = '';
      podcastData.value = null;
    }
  } catch (err: any) {
    alert(err?.message || '刪除頻道失敗');
  } finally {
    isMutatingChannel.value = false;
  }
};

const lyricsChannels = ref<Array<{ folder: string; label: string }>>([
  { folder: 'Lyrics_Daily', label: 'Daily' },
  { folder: 'Lyrics_BBC', label: 'BBC' }
]);
const targetLyricsFolder = ref('Lyrics_Daily');
const savingEpisodeId = ref<string | null>(null);
const savedEpisodeIds = ref<Record<string, boolean>>({});

const fetchLyricsChannels = async () => {
  try {
    const res = await fetch(`${config.public.apiBase}/english/lyrics/channels`);
    if (res.ok) {
      const json = await res.json();
      if (Array.isArray(json?.channels) && json.channels.length > 0) {
        lyricsChannels.value = json.channels;
        if (!lyricsChannels.value.some((c) => c.folder === targetLyricsFolder.value)) {
          targetLyricsFolder.value = lyricsChannels.value[0].folder;
        }
      }
    }
  } catch (e) {
    console.error('Failed to fetch lyrics channels:', e);
  }
};

const getPodcastDownloadUrl = (episode: Episode) => {
  if (!episode?.audio_url) return '#';
  const params = new URLSearchParams({
    audio_url: episode.audio_url,
    title: episode.title || 'Podcast Episode',
    published: episode.published || ''
  });
  return `${config.public.apiBase}/api/podcast_download?${params.toString()}`;
};

const saveToLyrics = async (episode: Episode) => {
  if (!episode.audio_url) return;
  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    router.push('/login');
    return;
  }

  savingEpisodeId.value = episode.id;
  try {
    const res = await fetch(`${config.public.apiBase}/api/podcast_save_to_lyrics`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        audio_url: episode.audio_url,
        title: episode.title || 'Podcast Episode',
        target_folder: targetLyricsFolder.value,
        published: episode.published || ''
      })
    });
    if (!res.ok) {
      const errJson = await res.json().catch(() => ({}));
      throw new Error(errJson?.detail || `HTTP ${res.status}`);
    }
    const result = await res.json();
    savedEpisodeIds.value = { ...savedEpisodeIds.value, [episode.id]: true };
    const chLabel = lyricsChannels.value.find((c) => c.folder === targetLyricsFolder.value)?.label || targetLyricsFolder.value;
    alert(`已收錄至「閱讀聽力 - ${chLabel}」：\n${result.filename}`);
  } catch (err: any) {
    alert(err?.message || '收錄失敗');
  } finally {
    savingEpisodeId.value = null;
  }
};

onMounted(async () => {
  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    router.push('/login');
    return;
  }
  await fetchPodcastChannels();
  if (podcastChannels.value.length > 0) {
    const exists = podcastChannels.value.some((ch) => ch.url === activeFeedUrl.value);
    if (!exists) {
      activeFeedUrl.value = podcastChannels.value[0].url;
    }
  }
  if (activeFeedUrl.value) {
    await fetchPodcastFeed(activeFeedUrl.value);
  }
  fetchLyricsChannels();
});

watch(
  () => route.params.feedUrl,
  (newVal) => {
    const decoded = newVal ? decodeURIComponent(String(newVal)) : '';
    if (decoded && decoded !== activeFeedUrl.value) {
      activeFeedUrl.value = decoded;
      fetchPodcastFeed(decoded);
    }
  }
);


const playingInfo = ref<{ episodeId: string | null; player: 'pc' | 'pi' | null }>({ episodeId: null, player: null });

const handlePlay = (episodeId: string, player: 'pc' | 'pi') => {
  if (playingInfo.value.episodeId === episodeId && playingInfo.value.player === player) {
    playingInfo.value = { episodeId: null, player: null };
  } else {
    playingInfo.value = { episodeId, player };
  }
};

const formatDate = (dateString: string) => {
  if (!dateString) return 'N/A';
  try {
    return new Date(dateString).toLocaleDateString(undefined, {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  } catch {
    return dateString; // Return original if parsing fails
  }
};

const formatDuration = (durationString: string) => {
  if (!durationString) return 'N/A';
  // Duration can be in 'HH:MM:SS' or 'MM:SS' or seconds
  const parts = durationString.split(':').map(Number);
  if (parts.length === 3) {
    return `${parts[0]}h ${parts[1]}m ${parts[2]}s`;
  } else if (parts.length === 2) {
    return `${parts[0]}m ${parts[1]}s`;
  } else {
    const totalSeconds = parseInt(durationString, 10);
    if (!isNaN(totalSeconds)) {
      const hours = Math.floor(totalSeconds / 3600);
      const minutes = Math.floor((totalSeconds % 3600) / 60);
      const seconds = totalSeconds % 60;
      let formatted = '';
      if (hours > 0) formatted += `${hours}h `;
      if (minutes > 0 || hours > 0) formatted += `${minutes}m `;
      formatted += `${seconds}s`;
      return formatted.trim();
    }
  }
  return durationString;
};
</script>

<style scoped>
/* Add any specific styles here if needed */
</style>
