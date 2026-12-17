<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen flex flex-col">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-2 sm:px-4 md:px-6 pb-6 pt-0 flex-grow">
      <div class="h-9" aria-hidden="true"></div>
      <div class="space-y-6">
      <div class="bg-white p-4 sm:p-6 rounded-xl shadow-xl">
        <!-- 標題與統計列 -->
        <div class="flex flex-col md:flex-row justify-between items-center gap-4 mb-5 pb-4 border-b border-gray-200">
          <div class="flex flex-wrap items-center gap-3">
            <h1 class="text-3xl sm:text-4xl font-extrabold text-gray-900">
              交易日行事曆
            </h1>
            <div class="flex flex-wrap gap-2 text-xs sm:text-sm font-semibold">
              <span class="px-2.5 py-1 rounded-full bg-blue-100 text-blue-800">
                交易日: {{ monthStats.tradingDays }} 天
              </span>
              <span class="px-2.5 py-1 rounded-full bg-red-100 text-red-700">
                休市/週末: {{ monthStats.offDays }} 天
              </span>
              <span class="px-2.5 py-1 rounded-full bg-amber-100 text-amber-800">
                個人備忘: {{ monthStats.memoCount }} 筆
              </span>
            </div>
          </div>

          <div class="flex items-center gap-2">
            <button
              @click="prevMonth"
              class="bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-2 px-4 rounded-lg transition"
            >
              &lt;
            </button>
            <button
              @click="goToday"
              class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-lg transition text-sm"
            >
              今天
            </button>
            <h2 class="text-xl sm:text-2xl font-extrabold mx-3 text-gray-800 min-w-[115px] text-center">
              {{ currentYear }} / {{ String(currentMonth + 1).padStart(2, '0') }}
            </h2>
            <button
              @click="nextMonth"
              class="bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-2 px-4 rounded-lg transition"
            >
              &gt;
            </button>
          </div>
        </div>

        <!-- 圖例 -->
        <div class="flex flex-wrap items-center gap-3 text-xs text-gray-600 mb-4">
          <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded bg-blue-200 inline-block"></span>今日</span>
          <span class="inline-flex items-center gap-1"><span class="w-3 h-3 rounded bg-red-200 inline-block"></span>休市/週末</span>
          <span class="inline-flex items-center gap-1"><span class="px-1.5 py-0.5 rounded bg-purple-100 text-purple-700 font-semibold">期指結算</span></span>
          <span class="inline-flex items-center gap-1"><span class="px-1.5 py-0.5 rounded bg-yellow-100 text-yellow-800 font-semibold">營收/財報</span></span>
          <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-green-500 inline-block"></span>盤後資料</span>
          <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-indigo-500 inline-block"></span>財經摘要</span>
          <span class="inline-flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-emerald-600 inline-block"></span>交易紀錄</span>
          <span class="inline-flex items-center gap-1"><span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-semibold">個人備忘</span></span>
        </div>

        <!-- 月曆格線 -->
        <div class="grid grid-cols-7 gap-1.5 sm:gap-2 text-gray-800">
          <div
            v-for="(day, idx) in daysOfWeek"
            :key="day"
            :class="idx === 0 || idx === 6 ? 'text-red-500' : 'text-gray-700'"
            class="font-bold text-sm sm:text-base text-center py-2 bg-gray-50 rounded-lg"
          >
            {{ day }}
          </div>

          <div
            v-for="day in calendarDays"
            :key="day.dateStr"
            @click="selectDay(day)"
            class="p-1.5 sm:p-2 border rounded-xl min-h-[96px] sm:min-h-[122px] flex flex-col justify-between cursor-pointer transition hover:shadow-md"
            :class="[
              !day.isCurrentMonth ? 'bg-gray-50 text-gray-400 opacity-60' : 'bg-white',
              day.isCurrentMonth && (day.isHoliday || day.isWeekend) ? '!bg-red-50 border-red-200' : 'border-gray-200',
              day.isToday ? '!bg-blue-50 border-blue-400' : '',
              selectedDateStr === day.dateStr ? 'ring-2 ring-blue-600 shadow-md' : ''
            ]"
          >
            <!-- 上排：日期數字 + Today / 圓點狀態 -->
            <div class="flex items-start justify-between gap-1">
              <span
                class="text-lg sm:text-2xl font-extrabold leading-none"
                :class="[
                  day.isToday ? 'text-blue-600' : '',
                  day.isCurrentMonth && !day.isToday && (day.isHoliday || day.isWeekend) ? 'text-red-600' : ''
                ]"
              >
                {{ day.day }}
              </span>
              <div class="flex items-center gap-1 flex-wrap justify-end">
                <span v-if="day.hasDailyData" title="已有盤後資料" class="w-2.5 h-2.5 rounded-full bg-green-500 inline-block"></span>
                <span v-if="day.memoFiles.length > 0" title="有財富汪得福摘要" class="w-2.5 h-2.5 rounded-full bg-indigo-500 inline-block"></span>
                <span v-if="day.trades.length > 0" title="有交易紀錄" class="w-2.5 h-2.5 rounded-full bg-emerald-600 inline-block"></span>
              </div>
            </div>

            <!-- 中下排：標籤（Today、休市名稱、台股固定重要日、個人備忘） -->
            <div class="mt-1 space-y-1 text-left overflow-hidden">
              <div v-if="day.isToday" class="text-xs sm:text-sm font-bold text-blue-600 leading-tight">
                Today
              </div>
              <div v-if="day.isHoliday" class="text-xs sm:text-sm font-bold text-red-600 leading-tight truncate" :title="day.holidayName">
                {{ day.holidayName }}
              </div>

              <!-- 方案 A 標籤 -->
              <div v-for="evt in day.marketEvents" :key="evt.label" class="leading-tight">
                <span
                  :class="evt.tone === 'futures' ? 'bg-purple-100 text-purple-700' : 'bg-yellow-100 text-yellow-800'"
                  class="inline-block px-1.5 py-0.5 rounded text-[11px] sm:text-xs font-semibold truncate max-w-full"
                >
                  {{ evt.label }}
                </span>
              </div>

              <!-- 方案 C 個人備忘標籤（最多顯示 2 筆） -->
              <div v-for="memo in day.personalMemos.slice(0, 2)" :key="memo.id" class="leading-tight">
                <span class="inline-block px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 text-[11px] sm:text-xs font-semibold truncate max-w-full">
                  {{ memo.title }}
                </span>
              </div>
              <div v-if="day.personalMemos.length > 2" class="text-[11px] text-amber-700 font-semibold">
                +{{ day.personalMemos.length - 2 }} 筆
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 當日詳情面板 (方案 B + 方案 C) -->
      <div v-if="selectedDay" class="bg-white p-4 sm:p-6 rounded-xl shadow-xl space-y-6">
        <div class="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-gray-200">
          <div class="flex flex-wrap items-center gap-3">
            <h3 class="text-2xl font-extrabold text-gray-900">
              {{ selectedDay.dateStr }} ({{ daysOfWeekZh[selectedDay.date.getDay()] }})
            </h3>
            <span
              v-if="selectedDay.isHoliday"
              class="px-3 py-1 rounded-full text-sm font-bold bg-red-100 text-red-700"
            >
              休市：{{ selectedDay.holidayName }}
            </span>
            <span
              v-else-if="selectedDay.isWeekend"
              class="px-3 py-1 rounded-full text-sm font-bold bg-red-100 text-red-700"
            >
              週末休市
            </span>
            <span
              v-else
              class="px-3 py-1 rounded-full text-sm font-bold bg-green-100 text-green-700"
            >
              台股交易日
            </span>
            <span
              v-for="evt in selectedDay.marketEvents"
              :key="evt.label"
              :class="evt.tone === 'futures' ? 'bg-purple-100 text-purple-700' : 'bg-yellow-100 text-yellow-800'"
              class="px-3 py-1 rounded-full text-sm font-bold"
            >
              {{ evt.label }}
            </span>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <!-- 左欄：市場資料、財經摘要、當日交易紀錄 (方案 B) -->
          <div class="space-y-5">
            <!-- 盤後資料狀態 -->
            <div class="p-4 rounded-xl bg-gray-50 border border-gray-200 space-y-2">
              <h4 class="font-bold text-gray-800 text-base">盤後資料與快速連結</h4>
              <div class="flex flex-wrap items-center gap-3 text-sm">
                <span :class="selectedDay.hasDailyData ? 'text-green-700 font-semibold' : 'text-gray-500'">
                  {{ selectedDay.hasDailyData ? '✓ 已收錄盤後交易資料' : '— 尚無盤後交易資料' }}
                </span>
                <span :class="selectedDay.hasPredictData ? 'text-blue-700 font-semibold' : 'text-gray-500'">
                  {{ selectedDay.hasPredictData ? '✓ 已有選股紀錄' : '' }}
                </span>
              </div>
              <div class="flex flex-wrap gap-2 pt-1">
                <NuxtLink to="/twstock/twstocklist_trrate" class="px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold transition">
                  前往交易排行
                </NuxtLink>
                <NuxtLink to="/twstock/twstockpredicta" class="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold transition">
                  前往台股選股
                </NuxtLink>
              </div>
            </div>

            <!-- 當日財富汪得福摘要 -->
            <div class="p-4 rounded-xl bg-gray-50 border border-gray-200 space-y-2">
              <div class="flex items-center justify-between">
                <h4 class="font-bold text-gray-800 text-base">財富汪得福 — 當日財經摘要</h4>
                <NuxtLink to="/twstock/twstockmemo1" class="text-xs text-blue-600 hover:underline font-semibold">
                  開啟完整頁面
                </NuxtLink>
              </div>
              <div v-if="selectedDay.memoFiles.length === 0" class="text-sm text-gray-500">
                當日無財經摘要檔案
              </div>
              <div v-else class="space-y-2">
                <div
                  v-for="fname in selectedDay.memoFiles"
                  :key="fname"
                  class="flex items-center justify-between bg-white p-2.5 rounded-lg border border-gray-200 gap-2"
                >
                  <span class="text-sm font-medium text-gray-800 truncate">{{ fname }}</span>
                  <button
                    @click="togglePreviewMemoFile(fname)"
                    class="px-2.5 py-1 rounded bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold whitespace-nowrap"
                  >
                    {{ previewMemoFile === fname ? '收合預覽' : '預覽內容' }}
                  </button>
                </div>
                <pre
                  v-if="previewMemoFile && selectedDay.memoFiles.includes(previewMemoFile)"
                  class="whitespace-pre-wrap font-sans text-xs sm:text-sm text-gray-800 bg-white p-4 rounded-lg border border-indigo-200 max-h-72 overflow-y-auto leading-relaxed"
                >{{ previewMemoContent }}</pre>
              </div>
            </div>

            <!-- 當日交易紀錄 -->
            <div class="p-4 rounded-xl bg-gray-50 border border-gray-200 space-y-2">
              <div class="flex items-center justify-between">
                <h4 class="font-bold text-gray-800 text-base">當日已結算交易紀錄</h4>
                <NuxtLink to="/twstock/twstockfavlist" class="text-xs text-blue-600 hover:underline font-semibold">
                  前往自選股清單
                </NuxtLink>
              </div>
              <div v-if="selectedDay.trades.length === 0" class="text-sm text-gray-500">
                當日無已結算交易紀錄
              </div>
              <div v-else class="space-y-2">
                <div
                  v-for="tx in selectedDay.trades"
                  :key="tx.id"
                  class="flex flex-wrap items-center justify-between bg-white p-2.5 rounded-lg border border-gray-200 text-sm gap-2"
                >
                  <span class="font-bold text-gray-800">{{ tx.stock_code }} {{ tx.stock_name }}</span>
                  <span class="text-gray-600">買 {{ tx.buy_price }} → 賣 {{ tx.sell_price }} ({{ tx.quantity }}張)</span>
                  <span :class="tx.profit_loss >= 0 ? 'text-red-600' : 'text-green-600'" class="font-bold">
                    {{ tx.profit_loss >= 0 ? '+' : '' }}{{ Math.round(tx.profit_loss).toLocaleString() }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- 右欄：個人行事曆備忘錄 (方案 C) -->
          <div class="p-4 rounded-xl bg-amber-50 border border-amber-200 space-y-4">
            <h4 class="font-bold text-gray-900 text-base">個人行事曆備忘錄</h4>

            <div v-if="selectedDay.personalMemos.length === 0" class="text-sm text-gray-600">
              尚未新增任何備忘，可在下方快速新增（例如：法說會、除權息、買賣提醒）。
            </div>
            <div v-else class="space-y-2">
              <div
                v-for="memo in selectedDay.personalMemos"
                :key="memo.id"
                class="bg-white p-3 rounded-lg border border-amber-200 space-y-1"
              >
                <div class="flex items-start justify-between gap-2">
                  <div class="font-bold text-gray-900">{{ memo.title }}</div>
                  <div class="flex items-center gap-1.5 shrink-0">
                    <button
                      @click="startEditMemo(memo)"
                      class="px-2 py-0.5 rounded bg-blue-100 hover:bg-blue-200 text-blue-700 text-xs font-semibold"
                    >
                      編輯
                    </button>
                    <button
                      @click="deleteMemo(memo.id)"
                      class="px-2 py-0.5 rounded bg-red-100 hover:bg-red-200 text-red-700 text-xs font-semibold"
                    >
                      刪除
                    </button>
                  </div>
                </div>
                <p v-if="memo.content" class="text-sm text-gray-700 whitespace-pre-wrap">{{ memo.content }}</p>
              </div>
            </div>

            <!-- 新增 / 編輯表單 -->
            <div class="bg-white p-3.5 rounded-lg border border-amber-200 space-y-2.5">
              <div class="text-sm font-bold text-gray-800">
                {{ editingMemoId ? '編輯備忘' : '+ 新增備忘' }}
              </div>
              <input
                type="text"
                v-model="memoForm.title"
                placeholder="標題（例：2330 法說會、0056 除息）"
                class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              />
              <textarea
                v-model="memoForm.content"
                rows="3"
                placeholder="詳細備註內容（選填）"
                class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
              ></textarea>
              <div class="flex justify-end gap-2">
                <button
                  v-if="editingMemoId"
                  @click="cancelEditMemo"
                  class="px-3 py-1.5 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-xs font-semibold"
                >
                  取消編輯
                </button>
                <button
                  @click="saveMemo"
                  :disabled="!memoForm.title.trim() || isSavingMemo"
                  class="px-4 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white text-xs font-semibold transition"
                >
                  {{ isSavingMemo ? '儲存中...' : (editingMemoId ? '更新備忘' : '新增備忘') }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
      </div>
    </main>
    <Footer />
  </div>
</template>

<script setup>
useHead({ title: '交易行事曆' });
import { ref, reactive, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import navbar from '~/components/navbar.vue';
import Footer from '~/components/footer.vue';

const router = useRouter();
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

const today = new Date();
const todayStr = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`;

const currentYear = ref(today.getFullYear());
const currentMonth = ref(today.getMonth());
const selectedDateStr = ref(todayStr);

const holidaysMap = ref({}); // { 'YYYY-MM-DD': holidayName }
const monthSummary = reactive({
  dailydata_dates: [],
  predict_dates: [],
  memo_files: {},
  trades_by_date: {},
  memos_by_date: {}
});

const previewMemoFile = ref('');
const previewMemoContent = ref('');
const editingMemoId = ref(null);
const isSavingMemo = ref(false);
const memoForm = reactive({
  title: '',
  content: ''
});

const daysOfWeek = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
const daysOfWeekZh = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];

const toDateStr = (d) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

const isNonTradingDay = (d) => {
  const dow = d.getDay();
  if (dow === 0 || dow === 6) return true;
  return Boolean(holidaysMap.value[toDateStr(d)]);
};

const shiftToTradingDay = (year, monthZero, day) => {
  const d = new Date(year, monthZero, day);
  while (isNonTradingDay(d)) {
    d.setDate(d.getDate() + 1);
  }
  return toDateStr(d);
};

// 方案 A：計算該月（及跨月順延）台股固定重要日期
const marketEventsByDate = computed(() => {
  const map = {};
  const addEvent = (dateStr, label, tone) => {
    if (!map[dateStr]) map[dateStr] = [];
    map[dateStr].push({ label, tone });
  };

  // 檢查前一個月與當月（處理月底順延或當月事件）
  for (const offset of [-1, 0]) {
    const base = new Date(currentYear.value, currentMonth.value + offset, 1);
    const y = base.getFullYear();
    const m0 = base.getMonth(); // 0-indexed

    // 1. 台指期結算日：每月第 3 個星期三
    let wedCount = 0;
    for (let day = 1; day <= 31; day++) {
      const dt = new Date(y, m0, day);
      if (dt.getMonth() !== m0) break;
      if (dt.getDay() === 3) {
        wedCount++;
        if (wedCount === 3) {
          addEvent(shiftToTradingDay(y, m0, day), '期指結算', 'futures');
          break;
        }
      }
    }

    // 2. 月營收公布截止日：每月 10 號
    addEvent(shiftToTradingDay(y, m0, 10), '營收截止', 'report');

    // 3. 季報 / 年報截止日
    if (m0 === 2) addEvent(shiftToTradingDay(y, m0, 31), '年報截止', 'report'); // 3/31
    if (m0 === 4) addEvent(shiftToTradingDay(y, m0, 15), 'Q1財報截止', 'report'); // 5/15
    if (m0 === 7) addEvent(shiftToTradingDay(y, m0, 14), 'Q2財報截止', 'report'); // 8/14
    if (m0 === 10) addEvent(shiftToTradingDay(y, m0, 14), 'Q3財報截止', 'report'); // 11/14
  }

  return map;
});

const fetchHolidays = async () => {
  try {
    const response = await fetch(`${apiBase}/api/twstock/holiday-schedule`);
    if (!response.ok) return;
    const data = await response.json();
    const map = {};
    data.forEach(holiday => {
      const d = holiday.Date.trim();
      const year = parseInt(d.substring(0, 3), 10) + 1911;
      const month = d.substring(3, 5);
      const day = d.substring(5, 7);
      map[`${year}-${month}-${day}`] = holiday.Name.trim();
    });
    holidaysMap.value = map;
  } catch (error) {
    console.error('Failed to fetch holidays:', error);
  }
};

const fetchMonthSummary = async () => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const y = currentYear.value;
    const m = currentMonth.value + 1;
    const res = await fetch(`${apiBase}/api/twstock/calendar_month_summary/${y}/${m}`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!res.ok) return;
    const data = await res.json();
    monthSummary.dailydata_dates = data.dailydata_dates || [];
    monthSummary.predict_dates = data.predict_dates || [];
    monthSummary.memo_files = data.memo_files || {};
    monthSummary.trades_by_date = data.trades_by_date || {};
    monthSummary.memos_by_date = data.memos_by_date || {};
  } catch (error) {
    console.error('Failed to fetch month summary:', error);
  }
};

const buildDayObj = (date, isCurrentMonth) => {
  const dateStr = toDateStr(date);
  const dow = date.getDay();
  const holidayName = holidaysMap.value[dateStr] || '';
  return {
    date,
    dateStr,
    day: date.getDate(),
    isCurrentMonth,
    isToday: dateStr === todayStr,
    isHoliday: Boolean(holidayName),
    holidayName,
    isWeekend: dow === 0 || dow === 6,
    marketEvents: marketEventsByDate.value[dateStr] || [],
    hasDailyData: monthSummary.dailydata_dates.includes(dateStr),
    hasPredictData: monthSummary.predict_dates.includes(dateStr),
    memoFiles: monthSummary.memo_files[dateStr] || [],
    trades: monthSummary.trades_by_date[dateStr] || [],
    personalMemos: monthSummary.memos_by_date[dateStr] || []
  };
};

const calendarDays = computed(() => {
  const year = currentYear.value;
  const month = currentMonth.value;
  const firstDayOfMonth = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const days = [];

  // 上個月補齊
  const prevMonthDays = new Date(year, month, 0).getDate();
  for (let i = firstDayOfMonth - 1; i >= 0; i--) {
    days.push(buildDayObj(new Date(year, month - 1, prevMonthDays - i), false));
  }

  // 當月
  for (let i = 1; i <= daysInMonth; i++) {
    days.push(buildDayObj(new Date(year, month, i), true));
  }

  // 下個月補齊
  let nextMonthDayCounter = 1;
  while (days.length % 7 !== 0) {
    days.push(buildDayObj(new Date(year, month + 1, nextMonthDayCounter++), false));
  }

  return days;
});

const monthStats = computed(() => {
  const curDays = calendarDays.value.filter(d => d.isCurrentMonth);
  const offDays = curDays.filter(d => d.isHoliday || d.isWeekend).length;
  const memoCount = curDays.reduce((sum, d) => sum + d.personalMemos.length, 0);
  return {
    tradingDays: curDays.length - offDays,
    offDays,
    memoCount
  };
});

const selectedDay = computed(() =>
  calendarDays.value.find(d => d.dateStr === selectedDateStr.value) || calendarDays.value.find(d => d.isCurrentMonth)
);

const selectDay = (day) => {
  selectedDateStr.value = day.dateStr;
  previewMemoFile.value = '';
  previewMemoContent.value = '';
  cancelEditMemo();
};

const prevMonth = () => {
  if (currentMonth.value === 0) {
    currentMonth.value = 11;
    currentYear.value--;
  } else {
    currentMonth.value--;
  }
  selectedDateStr.value = `${currentYear.value}-${String(currentMonth.value + 1).padStart(2, '0')}-01`;
  fetchMonthSummary();
};

const nextMonth = () => {
  if (currentMonth.value === 11) {
    currentMonth.value = 0;
    currentYear.value++;
  } else {
    currentMonth.value++;
  }
  selectedDateStr.value = `${currentYear.value}-${String(currentMonth.value + 1).padStart(2, '0')}-01`;
  fetchMonthSummary();
};

const goToday = () => {
  currentYear.value = today.getFullYear();
  currentMonth.value = today.getMonth();
  selectedDateStr.value = todayStr;
  fetchMonthSummary();
};

const togglePreviewMemoFile = async (fname) => {
  if (previewMemoFile.value === fname) {
    previewMemoFile.value = '';
    previewMemoContent.value = '';
    return;
  }
  previewMemoFile.value = fname;
  previewMemoContent.value = '載入中...';
  try {
    const res = await fetch(`${apiBase}/static/assets/twstock/memo1/${encodeURIComponent(fname)}`);
    if (!res.ok) throw new Error('無法讀取摘要');
    const text = await res.text();
    try {
      const parsed = JSON.parse(text);
      if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
        const body = parsed.content || parsed.summary || parsed.text;
        previewMemoContent.value = typeof body === 'string' ? body : JSON.stringify(parsed, null, 2);
      } else {
        previewMemoContent.value = JSON.stringify(parsed, null, 2);
      }
    } catch {
      previewMemoContent.value = text;
    }
  } catch {
    previewMemoContent.value = '讀取摘要失敗';
  }
};

const startEditMemo = (memo) => {
  editingMemoId.value = memo.id;
  memoForm.title = memo.title;
  memoForm.content = memo.content || '';
};

const cancelEditMemo = () => {
  editingMemoId.value = null;
  memoForm.title = '';
  memoForm.content = '';
};

const saveMemo = async () => {
  if (!memoForm.title.trim() || !selectedDay.value) return;
  isSavingMemo.value = true;
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const headers = {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    };

    if (editingMemoId.value) {
      const res = await fetch(`${apiBase}/users/me/calendar_memos/${editingMemoId.value}`, {
        method: 'PUT',
        headers,
        body: JSON.stringify({
          title: memoForm.title.trim(),
          content: memoForm.content.trim()
        })
      });
      if (!res.ok) throw new Error('更新備忘失敗');
    } else {
      const res = await fetch(`${apiBase}/users/me/calendar_memos`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          memo_date: selectedDay.value.dateStr,
          title: memoForm.title.trim(),
          content: memoForm.content.trim()
        })
      });
      if (!res.ok) throw new Error('新增備忘失敗');
    }
    cancelEditMemo();
    await fetchMonthSummary();
  } catch (e) {
    alert(e.message || '儲存失敗');
  } finally {
    isSavingMemo.value = false;
  }
};

const deleteMemo = async (memoId) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const res = await fetch(`${apiBase}/users/me/calendar_memos/${memoId}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!res.ok) throw new Error('刪除失敗');
    if (editingMemoId.value === memoId) cancelEditMemo();
    await fetchMonthSummary();
  } catch (e) {
    alert(e.message || '刪除失敗');
  }
};

onMounted(async () => {
  await fetchHolidays();
  await fetchMonthSummary();
});
</script>
