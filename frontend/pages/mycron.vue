<template>
  <div class="min-h-screen bg-gray-100 flex flex-col font-sans">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-3 sm:px-6 pb-6 pt-0 max-w-4xl flex-grow">
      <div class="h-9" aria-hidden="true"></div>
      <div v-if="checkingAuth" class="bg-white rounded-xl shadow-md p-10 text-center text-gray-600">
        驗證權限中...
      </div>

      <div v-else-if="!isAdmin" class="bg-white rounded-xl shadow-xl p-10 text-center max-w-md mx-auto">
        <h1 class="text-2xl font-bold text-red-600 mb-3">無權限存取</h1>
        <p class="text-gray-600 mb-6">此頁面僅限管理員帳號查看與修改排程設定。</p>
        <NuxtLink to="/" class="inline-block px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition">
          返回首頁
        </NuxtLink>
      </div>

      <div v-else class="space-y-6">
        <div class="bg-white rounded-xl shadow-xl p-6">
          <h1 class="text-3xl font-extrabold text-gray-900 mb-1">系統排程管理 (Cron Manager)</h1>
          <p class="text-sm text-gray-500">管理音響定時播放、台股盤後/選股與英文學習排程任務</p>
        </div>

        <!-- 新增 / 修改排程 -->
        <div class="bg-white rounded-xl shadow-xl p-6">
          <h2 class="text-xl font-bold text-gray-800 mb-4 pb-2 border-b border-gray-200">設定排程任務</h2>
          <form @submit.prevent="saveCron" class="space-y-5">
            <div>
              <label class="block text-sm font-semibold text-gray-700 mb-1.5">選擇任務</label>
              <select
                v-model="form.task_name"
                required
                class="w-full border border-gray-300 rounded-lg px-3 py-2.5 bg-white text-gray-900 font-medium focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option v-for="task in taskList" :key="task.name" :value="task.name">
                  {{ task.title }} ({{ task.name }})
                </option>
              </select>

              <!-- 任務說明與建議時間 -->
              <div v-if="selectedTaskMeta" class="mt-3 p-3.5 rounded-lg bg-blue-50 border border-blue-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div class="text-sm text-blue-900 space-y-0.5">
                  <div class="font-semibold">{{ selectedTaskMeta.description }}</div>
                  <div class="text-xs text-blue-700">建議時間：{{ selectedTaskMeta.recommendedLabel }}</div>
                </div>
                <button
                  type="button"
                  @click="applyRecommendedSchedule"
                  class="px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold whitespace-nowrap self-start sm:self-center transition"
                >
                  套用建議時間
                </button>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-semibold text-gray-700 mb-1.5">小時 (0-23)</label>
                <input
                  type="number"
                  v-model.number="form.hour"
                  min="0"
                  max="23"
                  required
                  class="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label class="block text-sm font-semibold text-gray-700 mb-1.5">分鐘 (0-59)</label>
                <input
                  type="number"
                  v-model.number="form.minute"
                  min="0"
                  max="59"
                  required
                  class="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div>
              <label class="block text-sm font-semibold text-gray-700 mb-2">執行星期（未勾選代表每天）</label>
              <div class="flex flex-wrap gap-2">
                <label
                  v-for="day in days"
                  :key="day.value"
                  :class="form.day_of_week.includes(day.value) ? 'bg-blue-600 text-white border-blue-600' : 'bg-gray-100 text-gray-700 border-gray-300 hover:bg-gray-200'"
                  class="px-3 py-1.5 rounded-full border text-sm font-semibold cursor-pointer transition select-none"
                >
                  <input type="checkbox" :value="day.value" v-model="form.day_of_week" class="hidden" />
                  {{ day.label }}
                </label>
              </div>
            </div>

            <div class="flex flex-wrap gap-3 pt-2">
              <button
                type="submit"
                :disabled="loading"
                class="px-5 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-semibold transition"
              >
                {{ loading ? '儲存中...' : '儲存排程' }}
              </button>
              <button
                type="button"
                @click="triggerJob(form.task_name)"
                :disabled="loading"
                class="px-5 py-2.5 rounded-lg bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white font-semibold transition"
              >
                立即執行一次
              </button>
              <button
                type="button"
                @click="openLogModal(form.task_name)"
                class="px-5 py-2.5 rounded-lg bg-gray-600 hover:bg-gray-700 text-white font-semibold transition"
              >
                查看 Log
              </button>
            </div>
          </form>
        </div>

        <!-- 目前啟用中的排程 -->
        <div class="bg-white rounded-xl shadow-xl p-6">
          <div class="flex items-center justify-between mb-4 pb-2 border-b border-gray-200">
            <h2 class="text-xl font-bold text-gray-800">目前啟用中的排程 ({{ activeJobs.length }})</h2>
            <button @click="fetchJobs" class="text-sm text-blue-600 hover:underline font-semibold">重新整理</button>
          </div>

          <div v-if="activeJobs.length === 0" class="text-center py-8 text-gray-500">
            目前沒有設定任何排程任務。
          </div>

          <div v-else class="space-y-3">
            <div
              v-for="job in activeJobs"
              :key="job.task_name"
              class="p-4 rounded-xl border border-gray-200 bg-gray-50 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
            >
              <div class="space-y-1">
                <div class="flex flex-wrap items-center gap-2">
                  <span
                    :class="getCategoryBadgeClass(getTaskMeta(job.task_name).category)"
                    class="px-2 py-0.5 rounded text-xs font-bold"
                  >
                    {{ getTaskMeta(job.task_name).category }}
                  </span>
                  <h3 class="text-base font-bold text-gray-900">
                    {{ getTaskMeta(job.task_name).title }}
                  </h3>
                </div>
                <div class="text-sm text-gray-700 font-semibold">
                  執行時間：<span class="text-blue-700">{{ formatHumanSchedule(job.schedule) }}</span>
                  <span class="text-xs text-gray-400 font-mono ml-2">({{ job.schedule }})</span>
                </div>
                <div class="text-xs text-gray-500 font-mono">
                  檔案：{{ job.task_name }}
                </div>
              </div>

              <div class="flex flex-wrap gap-2 shrink-0">
                <button
                  @click="openLogModal(job.task_name)"
                  class="px-3 py-1.5 rounded-lg bg-gray-600 hover:bg-gray-700 text-white text-xs font-semibold transition"
                >
                  查看 Log
                </button>
                <button
                  @click="triggerJob(job.task_name)"
                  :disabled="loading"
                  class="px-3 py-1.5 rounded-lg bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white text-xs font-semibold transition"
                >
                  立即執行
                </button>
                <button
                  @click="deleteJob(job.task_name)"
                  :disabled="loading"
                  class="px-3 py-1.5 rounded-lg bg-red-500 hover:bg-red-600 disabled:opacity-50 text-white text-xs font-semibold transition"
                >
                  清除排程
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- Log 檢視 Modal -->
    <div v-if="logModal.open" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl max-w-3xl w-full p-6 space-y-4">
        <div class="flex items-center justify-between border-b pb-3">
          <div>
            <h3 class="text-lg font-bold text-gray-900">
              {{ getTaskMeta(logModal.taskName).title }} — 執行紀錄
            </h3>
            <p class="text-xs text-gray-500 font-mono">{{ logModal.logFile || logModal.taskName }}</p>
          </div>
          <button @click="logModal.open = false" class="text-gray-500 hover:text-gray-800 text-xl font-bold px-2">×</button>
        </div>

        <pre class="bg-gray-900 text-green-300 text-xs font-mono p-4 rounded-lg max-h-[60vh] overflow-auto whitespace-pre-wrap leading-relaxed">{{ logModal.loading ? '載入 Log 中...' : logModal.content }}</pre>

        <div class="flex justify-end gap-2">
          <button
            @click="openLogModal(logModal.taskName)"
            class="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold"
          >
            重新整理
          </button>
          <button
            @click="logModal.open = false"
            class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold"
          >
            關閉
          </button>
        </div>
      </div>
    </div>

    <footer />
  </div>
</template>

<script setup>
useHead({ title: '排程管理' });
import { ref, reactive, computed, onMounted, watch } from 'vue';
import { useRuntimeConfig } from '#app';
import { useRouter } from 'vue-router';

const router = useRouter();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const checkingAuth = ref(true);
const isAdmin = ref(false);
const activeJobs = ref([]);
const loading = ref(false);

const TASK_META = {
  'cron_mpd_task.py': {
    category: '音響播放',
    title: '【音響播放】定時啟動 MPD 音樂播放',
    description: '於指定時間自動啟動音響播放（與 piplayer 頁面「定期播放設定」連動）。',
    recommendedLabel: '每天 08:00',
    recHour: 8,
    recMinute: 0,
    recDays: []
  },
  'cron_twstockjsonlist1.py': {
    category: '台股排行',
    title: '【台股排行 1】周轉率 / 成交量 / 漲停排行抓取',
    description: '從外部網站抓取每日周轉率、成交量與漲停排行，並過濾低於 1000 張個股。',
    recommendedLabel: '週一~五 15:00',
    recHour: 15,
    recMinute: 0,
    recDays: [1, 2, 3, 4, 5]
  },
  'cron_twstockjsonlist2.py': {
    category: '台股排行',
    title: '【台股排行 2】1~5 日漲跌幅排行抓取',
    description: '抓取 1 日、2 日、3 日、5 日漲跌幅排行清單，並過濾低於 1000 張個股。',
    recommendedLabel: '週一~五 15:05',
    recHour: 15,
    recMinute: 5,
    recDays: [1, 2, 3, 4, 5]
  },
  'cron_twstocktrandata.py': {
    category: '台股盤後',
    title: '【台股盤後】下載每日上市櫃盤後資料 (JSON)',
    description: '從證交所與櫃買中心下載每日全部個股盤後成交價量 JSON。',
    recommendedLabel: '週一~五 15:10',
    recHour: 15,
    recMinute: 10,
    recDays: [1, 2, 3, 4, 5]
  },
  'cron_twstock_sync_db.py': {
    category: '台股資料庫',
    title: '【台股資料庫】更新關注清單與 30 日 DB 同步',
    description: '從近 20 日排行更新 mytwstocklist.json，並同步/裁剪資料庫保留近 30 個交易日資料。',
    recommendedLabel: '週一~五 15:20',
    recHour: 15,
    recMinute: 20,
    recDays: [1, 2, 3, 4, 5]
  },
  'cron_twstocktrandata_predict.py': {
    category: '台股選股',
    title: '【台股選股】計算技術指標並產出選股名單',
    description: '依資料庫近 30 日交易資料計算 14 種技術指標選股策略（a~n）。',
    recommendedLabel: '週一~五 15:30',
    recHour: 15,
    recMinute: 30,
    recDays: [1, 2, 3, 4, 5]
  },
  'cron_podcast_channels_task.py': {
    category: '英文學習',
    title: '【英文學習】更新最新播客頻道快取',
    description: '預先抓取最新播客的所有頻道最新集數並更新伺服器快取。',
    recommendedLabel: '每天 06:00',
    recHour: 6,
    recMinute: 0,
    recDays: []
  }
};

const taskList = Object.entries(TASK_META).map(([name, meta]) => ({ name, ...meta }));

const days = [
  { label: '週日', value: 0 },
  { label: '週一', value: 1 },
  { label: '週二', value: 2 },
  { label: '週三', value: 3 },
  { label: '週四', value: 4 },
  { label: '週五', value: 5 },
  { label: '週六', value: 6 }
];

const form = ref({
  task_name: 'cron_twstocktrandata.py',
  hour: 15,
  minute: 10,
  day_of_week: [1, 2, 3, 4, 5]
});

const logModal = reactive({
  open: false,
  taskName: '',
  logFile: '',
  content: '',
  loading: false
});

const selectedTaskMeta = computed(() => TASK_META[form.value.task_name] || null);

const getTaskMeta = (taskName) => {
  return TASK_META[taskName] || {
    category: '其他',
    title: taskName,
    description: '',
    recommendedLabel: ''
  };
};

const getCategoryBadgeClass = (category) => {
  if (category.startsWith('台股')) return 'bg-blue-100 text-blue-800';
  if (category === '音響播放') return 'bg-purple-100 text-purple-800';
  if (category === '英文學習') return 'bg-emerald-100 text-emerald-800';
  return 'bg-gray-200 text-gray-700';
};

const applyRecommendedSchedule = () => {
  const meta = selectedTaskMeta.value;
  if (!meta) return;
  form.value.hour = meta.recHour;
  form.value.minute = meta.recMinute;
  form.value.day_of_week = [...meta.recDays];
};

watch(() => form.value.task_name, () => {
  applyRecommendedSchedule();
});

const formatHumanSchedule = (schedule) => {
  if (!schedule) return '';
  const parts = schedule.trim().split(/\s+/);
  if (parts.length < 5) return schedule;
  const min = String(parts[0]).padStart(2, '0');
  const hr = String(parts[1]).padStart(2, '0');
  const dow = parts[4];
  const dayNames = ['日', '一', '二', '三', '四', '五', '六'];
  let dayLabel = '每天';
  if (dow !== '*') {
    if (dow === '1,2,3,4,5' || dow === '1-5') {
      dayLabel = '週一~五';
    } else {
      dayLabel = '週' + dow.split(',').map(d => dayNames[Number(d)] ?? d).join('、');
    }
  }
  return `${dayLabel} ${hr}:${min}`;
};

const getAuthHeaders = () => {
  const token = localStorage.getItem('authToken');
  return token ? { Authorization: `Bearer ${token}` } : {};
};

const fetchJobs = async () => {
  try {
    const res = await fetch(`${apiBase}/api/cron`, {
      headers: getAuthHeaders()
    });
    if (res.ok) {
      activeJobs.value = await res.json();
    }
  } catch (e) {
    console.error(e);
  }
};

const saveCron = async () => {
  loading.value = true;
  try {
    const payload = {
      task_name: form.value.task_name,
      hour: form.value.hour,
      minute: form.value.minute,
      day_of_week: form.value.day_of_week.length > 0 ? form.value.day_of_week : null
    };

    const res = await fetch(`${apiBase}/api/cron`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders()
      },
      body: JSON.stringify(payload)
    });

    if (res.ok) {
      alert('排程設定已儲存');
      await fetchJobs();
    } else {
      const err = await res.json();
      alert(`Error: ${err.detail || '儲存排程失敗'}`);
    }
  } catch (e) {
    console.error(e);
    alert('連線伺服器失敗');
  } finally {
    loading.value = false;
  }
};

const deleteJob = async (taskName) => {
  const title = getTaskMeta(taskName).title;
  if (!confirm(`確定要清除「${title}」的排程嗎？`)) return;

  loading.value = true;
  try {
    const res = await fetch(`${apiBase}/api/cron?task_name=${encodeURIComponent(taskName)}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });

    if (res.ok) {
      alert('已清除排程');
      await fetchJobs();
    } else {
      const err = await res.json();
      alert(`Error: ${err.detail || '清除排程失敗'}`);
    }
  } catch (e) {
    console.error(e);
    alert('連線伺服器失敗');
  } finally {
    loading.value = false;
  }
};

const triggerJob = async (taskName) => {
  const title = getTaskMeta(taskName).title;
  if (!confirm(`確定要立即執行「${title}」嗎？`)) return;

  loading.value = true;
  try {
    const res = await fetch(`${apiBase}/api/cron/trigger?task_name=${encodeURIComponent(taskName)}`, {
      method: 'POST',
      headers: getAuthHeaders()
    });

    if (res.ok) {
      alert('已送出立即執行指令，稍後可點擊「查看 Log」確認結果。');
    } else {
      const err = await res.json();
      alert(`Error: ${err.detail || '立即執行失敗'}`);
    }
  } catch (e) {
    console.error(e);
    alert('連線伺服器失敗');
  } finally {
    loading.value = false;
  }
};

const openLogModal = async (taskName) => {
  logModal.open = true;
  logModal.taskName = taskName;
  logModal.logFile = '';
  logModal.content = '';
  logModal.loading = true;
  try {
    const res = await fetch(`${apiBase}/api/cron/logs?task_name=${encodeURIComponent(taskName)}&lines=80`, {
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (!res.ok) {
      logModal.content = data.detail || '讀取 Log 失敗';
    } else {
      logModal.logFile = data.log_file || '';
      logModal.content = data.content || '';
    }
  } catch (e) {
    logModal.content = '連線伺服器失敗';
  } finally {
    logModal.loading = false;
  }
};

onMounted(async () => {
  const token = localStorage.getItem('authToken');
  if (!token) {
    router.push('/login');
    return;
  }
  try {
    const res = await fetch(`${apiBase}/users/me/`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (res.ok) {
      const me = await res.json();
      isAdmin.value = Boolean(me.is_admin);
      if (isAdmin.value) {
        await fetchJobs();
      }
    }
  } catch (e) {
    console.error(e);
  } finally {
    checkingAuth.value = false;
  }
});
</script>
