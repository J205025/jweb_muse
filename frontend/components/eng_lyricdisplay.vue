<template>
  <div v-if="(engLyrics.length > 0 || chLyrics.length > 0) && !isLiveStream" class="bg-white p-6 rounded-lg shadow-xl mt-6">
    <div class="flex flex-wrap justify-between items-center gap-2 mb-4">
      <h3 class="text-xl font-bold text-gray-800">Lyrics</h3>
      <div class="flex flex-wrap gap-2">
        <a
          v-if="engLyrics.length > 0 && engDownloadUrl"
          :href="engDownloadUrl"
          class="px-3 py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded transition-colors shadow text-sm"
        >
          下載英文 (.lrc)
        </a>
        <a
          v-if="chLyrics.length > 0 && chDownloadUrl"
          :href="chDownloadUrl"
          class="px-3 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded transition-colors shadow text-sm"
        >
          下載中文 (.lrc)
        </a>
        <button 
          @click="toggleAutoScroll"
          :class="[
            'px-4 py-2 font-semibold rounded transition-colors shadow text-sm',
            isAutoScrollEnabled ? 'bg-green-500 hover:bg-green-600 text-white' : 'bg-gray-300 hover:bg-gray-400 text-gray-800'
          ]"
        >
          自動捲動：{{ isAutoScrollEnabled ? '開' : '關' }}
        </button>
        <button 
          @click="toggleMode"
          class="px-4 py-2 bg-blue-500 text-white font-semibold rounded hover:bg-blue-600 transition-colors shadow text-sm"
        >
          顯示模式：{{ modeLabel }}
        </button>
      </div>
    </div>
    <div ref="lyricsContainer" v-if="displayMode !== 'none'" class="lyrics-container relative max-h-[500px] overflow-y-auto">
      <div 
        v-for="(line, index) in combinedLyrics" 
        :key="index"
        :class="[
          'lyrics-line py-2 px-4 rounded transition-all duration-300 text-center whitespace-pre-wrap w-[85%] mx-auto',
          line.isActive ? 'bg-blue-100 text-blue-800 font-semibold transform scale-105' : 'text-gray-600'
        ]"
      >
        <template v-if="displayMode === 'both'">
          <div class="font-medium text-lg">{{ line.engText }}</div>
          <div class="text-md text-gray-500 mt-1" :class="{'text-blue-600 font-semibold': line.isActive}">{{ line.chText }}</div>
        </template>
        <template v-else>
          <div class="text-lg">{{ line.text }}</div>
        </template>
      </div>
    </div>
    <div v-if="!lyricsLoaded && lyricsChecked" class="text-center text-gray-500 py-4">
      此曲目尚無字幕檔
    </div>
    <div v-if="!lyricsChecked" class="text-center text-gray-500 py-4">
      檢查字幕中...
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, computed } from 'vue';

// Props
const props = defineProps({
  trackPath: {
    type: String,
    default: ''
  },
  currentTime: {
    type: Number,
    default: 0
  },
  isLiveStream: {
    type: Boolean,
    default: false
  },
  apiBase: {
    type: String,
    required: true
  },
  folderName: {
    type: String,
    default: 'Lyrics_Daily'
  },
  refreshKey: {
    type: Number,
    default: 0
  }
});

// Reactive state
const engLyrics = ref([]);
const chLyrics = ref([]);
const lyricsLoaded = ref(false);
const lyricsChecked = ref(false);
const lyricsContainer = ref(null);
const isAutoScrollEnabled = ref(true);

const displayMode = ref('both'); // 'eng', 'ch', 'both', 'none'

const currentFileStem = computed(() => {
  if (!props.trackPath || props.trackPath === 'LIVE_STREAM') return '';
  const match = props.trackPath.match(/([^\/]+)\.[^.]+$/);
  return match ? match[1] : '';
});

const engDownloadUrl = computed(() => {
  if (!currentFileStem.value || !props.folderName) return '';
  return `${props.apiBase}/english/lyrics/${encodeURIComponent(props.folderName)}/download?filename=${encodeURIComponent(`${currentFileStem.value}_eng.lrc`)}`;
});

const chDownloadUrl = computed(() => {
  if (!currentFileStem.value || !props.folderName) return '';
  return `${props.apiBase}/english/lyrics/${encodeURIComponent(props.folderName)}/download?filename=${encodeURIComponent(`${currentFileStem.value}_ch.lrc`)}`;
});

const toggleAutoScroll = () => {
  isAutoScrollEnabled.value = !isAutoScrollEnabled.value;
};

const toggleMode = () => {
  const modes = ['both', 'eng', 'ch', 'none'];
  const currentIndex = modes.indexOf(displayMode.value);
  displayMode.value = modes[(currentIndex + 1) % modes.length];
};

const modeLabel = computed(() => {
  switch(displayMode.value) {
    case 'eng': return '僅英文';
    case 'ch': return '僅中文';
    case 'both': return '中英雙語';
    case 'none': return '隱藏';
    default: return '';
  }
});

const combinedLyrics = computed(() => {
  if (displayMode.value === 'none') return [];
  if (displayMode.value === 'eng') return engLyrics.value;
  if (displayMode.value === 'ch') return chLyrics.value;
  
  // merge by time
  const timeMap = new Map();
  engLyrics.value.forEach(line => {
    timeMap.set(line.time, { time: line.time, engText: line.text, isActive: line.isActive });
  });
  chLyrics.value.forEach(line => {
    if (timeMap.has(line.time)) {
      timeMap.get(line.time).chText = line.text;
      if (line.isActive) {
        timeMap.get(line.time).isActive = true;
      }
    } else {
      timeMap.set(line.time, { time: line.time, chText: line.text, isActive: line.isActive });
    }
  });
  
  const sortedTimes = Array.from(timeMap.keys()).sort((a, b) => a - b);
  return sortedTimes.map(t => {
    const item = timeMap.get(t);
    return {
      time: t,
      text: [item.engText, item.chText].filter(Boolean).join('\n'),
      isActive: item.isActive,
      engText: item.engText || '',
      chText: item.chText || ''
    };
  });
});

// Parse LRC file content into an array of timed lyrics
const parseLRC = (lrcContent) => {
  const lines = lrcContent.split('\n');
  const parsedLyrics = [];
  
  // Regular expression to match time stamps [mm:ss.xx] or [mm:ss]
  const timeRegex = /\[(\d{2}):(\d{2})\.?(\d{2})?\]/g;
  
  lines.forEach(line => {
    const matches = [...line.matchAll(timeRegex)];
    if (matches.length > 0) {
      // Extract the text after removing all time stamps
      const text = line.replace(timeRegex, '').trim();
      if (text) {
        matches.forEach(match => {
          const minutes = parseInt(match[1], 10);
          const seconds = parseInt(match[2], 10);
          const centiseconds = match[3] ? parseInt(match[3], 10) : 0;
          const timeInSeconds = minutes * 60 + seconds + centiseconds / 100;
          
          parsedLyrics.push({
            time: timeInSeconds,
            text: text,
            isActive: false
          });
        });
      }
    }
  });
  
  // Sort by time
  parsedLyrics.sort((a, b) => a.time - b.time);
  return parsedLyrics;
};

// Load lyrics for the current track
const loadLyrics = async (trackPath) => {
  if (!trackPath || trackPath === 'LIVE_STREAM') {
    engLyrics.value = [];
    chLyrics.value = [];
    lyricsLoaded.value = false;
    lyricsChecked.value = true;
    return;
  }
  
  lyricsChecked.value = false;
  lyricsLoaded.value = false;
  
  try {
    const fileNameMatch = trackPath.match(/([^\/]+)\.[^.]+$/);
    const fileName = fileNameMatch ? fileNameMatch[1] : '';
    
    if (!fileName) throw new Error('Invalid track path');
    
    const cacheBuster = props.refreshKey ? `?t=${props.refreshKey}` : '';
    const engUrl = `${props.apiBase}/static/assets/english/Lyrics/${encodeURIComponent(props.folderName)}/${encodeURIComponent(fileName)}_eng.lrc${cacheBuster}`;
    const chUrl = `${props.apiBase}/static/assets/english/Lyrics/${encodeURIComponent(props.folderName)}/${encodeURIComponent(fileName)}_ch.lrc${cacheBuster}`;
    
    const [engRes, chRes] = await Promise.all([
      fetch(engUrl).catch(() => ({ ok: false })),
      fetch(chUrl).catch(() => ({ ok: false }))
    ]);
    
    if (engRes.ok) {
      const engContent = await engRes.text();
      engLyrics.value = parseLRC(engContent);
    } else {
      engLyrics.value = [];
    }
    
    if (chRes.ok) {
      const chContent = await chRes.text();
      chLyrics.value = parseLRC(chContent);
    } else {
      chLyrics.value = [];
    }
    
    if (engLyrics.value.length > 0 || chLyrics.value.length > 0) {
      lyricsLoaded.value = true;
      console.log(`Lyrics loaded for ${fileName}`);
    } else {
      lyricsLoaded.value = false;
    }
  } catch (error) {
    console.log(`No lyrics file found for ${trackPath}`);
    engLyrics.value = [];
    chLyrics.value = [];
    lyricsLoaded.value = false;
  } finally {
    lyricsChecked.value = true;
  }
};

let lastActiveIndexEng = -1;
let lastActiveIndexCh = -1;

// Update active lyrics line based on current time
const updateActiveLyrics = (currentTime) => {
  let changed = false;

  const updateArray = (arr, lastIndexRef) => {
    if (arr.length === 0) return lastIndexRef;
    let activeIndex = -1;
    for (let i = 0; i < arr.length; i++) {
      if (currentTime >= arr[i].time) {
        activeIndex = i;
      } else {
        break;
      }
    }
    if (activeIndex !== lastIndexRef) {
      changed = true;
    }
    arr.forEach((line, index) => {
      line.isActive = index === activeIndex;
    });
    return activeIndex;
  };
  
  lastActiveIndexEng = updateArray(engLyrics.value, lastActiveIndexEng);
  lastActiveIndexCh = updateArray(chLyrics.value, lastActiveIndexCh);
  
  if (changed && isAutoScrollEnabled.value) {
    nextTick(() => {
      const activeElement = document.querySelector('.lyrics-line.bg-blue-100');
      if (activeElement && lyricsContainer.value) {
        lyricsContainer.value.scrollTo({ 
          top: activeElement.offsetTop,
          behavior: 'smooth' 
        });
      }
    });
  }
};

// Watch for track / folder / refresh changes
watch([() => props.trackPath, () => props.folderName, () => props.refreshKey], ([newTrackPath]) => {
  lastActiveIndexEng = -1;
  lastActiveIndexCh = -1;
  if (newTrackPath && !props.isLiveStream) {
    loadLyrics(newTrackPath);
  } else {
    engLyrics.value = [];
    chLyrics.value = [];
    lyricsLoaded.value = false;
    lyricsChecked.value = true;
  }
}, { immediate: true });

// Watch for time updates
watch(() => props.currentTime, (newTime) => {
  if (lyricsLoaded.value) {
    updateActiveLyrics(newTime);
  }
});
</script>

<style scoped>
.lyrics-container {
  scroll-behavior: smooth;
}
</style>