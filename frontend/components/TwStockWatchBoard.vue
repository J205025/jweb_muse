<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen flex flex-col">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-2 sm:px-4 md:px-6 pb-6 pt-0 flex-grow">
      <TwStockCategoryBar v-if="categoryGroup === 'my_stocks'" :group="categoryGroup" />
      <div v-else class="h-9" aria-hidden="true"></div>
      <div class="bg-white p-4 rounded-lg shadow-xl">
        <TwStockCategoryBar v-if="categoryGroup !== 'my_stocks'" :group="categoryGroup" />
        <div class="flex flex-col sm:flex-row justify-between items-center mb-4 gap-3">
          <h1 class="text-2xl sm:text-3xl md:text-4xl font-extrabold text-gray-900">
            {{ title }}
          </h1>
          <div class="flex flex-wrap items-center gap-2">
            <button
              @click="showAddStockModal = true"
              class="px-4 py-2 bg-indigo-600 text-white font-semibold rounded-lg shadow-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            >
              {{ addButtonText }}
            </button>
            <template v-if="showExportImport">
              <button
                @click="exportList"
                class="px-4 py-2 bg-yellow-500 text-white font-semibold rounded-lg shadow-md hover:bg-yellow-600 focus:outline-none focus:ring-2 focus:ring-yellow-400"
              >
                匯出清單
              </button>
              <button
                @click="triggerImportList"
                class="px-4 py-2 bg-purple-500 text-white font-semibold rounded-lg shadow-md hover:bg-purple-600 focus:outline-none focus:ring-2 focus:ring-purple-400"
              >
                匯入清單
              </button>
              <input type="file" ref="fileInput" @change="importList" accept=".json,.txt,.csv" class="hidden" />
            </template>
            <button
              @click="fetchRealtimePricesForAllStocks"
              :disabled="stocks.length === 0"
              class="px-4 py-2 bg-green-600 text-white font-semibold rounded-lg shadow-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-400 disabled:opacity-50"
            >
              更新即時量價
            </button>
          </div>
        </div>

        <div v-if="isLoading" class="mt-6 text-center text-gray-600">
          <p>Loading...</p>
        </div>
        <div v-if="errorMessage" class="mt-6 text-red-600 bg-red-100 p-3 rounded-lg">
          {{ errorMessage }}
        </div>
        <div v-if="!isLoading && stocks.length === 0 && !errorMessage" class="mt-6 text-center text-gray-600">
          目前清單內沒有股票資料
        </div>

        <div v-if="!isLoading && stocks.length > 0" class="space-y-8 mt-6">
          <template v-for="section in marketSections" :key="section.id">
            <div v-if="section.stocks.length > 0" class="overflow-x-auto">
              <h2 class="text-2xl font-bold text-gray-800 mb-3">
                {{ section.title }}
                <span class="text-sm font-normal text-gray-500 ml-2">(總計: {{ section.stocks.length }} 檔)</span>
              </h2>
              <table class="min-w-[1120px] w-full bg-white md:table-fixed">
                <colgroup class="hidden md:table-column-group">
                  <col class="w-10" />
                  <col class="w-16" />
                  <col class="w-28" />
                  <col class="w-20" />
                  <col class="w-20" />
                  <col class="w-24" />
                  <col class="w-36" />
                  <col class="w-20" />
                  <col class="w-20" />
                  <col class="w-20" />
                  <col class="w-20" />
                  <col class="w-16" />
                  <col v-if="showAddToObserve || showAddToFavorite" :class="showAddToObserve && showAddToFavorite ? 'w-28' : 'w-20'" />
                  <col class="w-32" />
                  <col class="w-16" />
                </colgroup>
                <thead class="bg-gray-800 text-white hidden md:table-header-group">
                  <tr>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">#</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">代號</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">名稱</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ formatCDate(section.latestDate) }}價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ formatCDate(section.latestDate) }}量</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">均線趨勢</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">技術訊號</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時%</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時量</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">取得量價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">K線</th>
                    <th v-if="showAddToObserve || showAddToFavorite" class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">
                      {{ showAddToObserve && showAddToFavorite ? '自選/觀察' : (showAddToFavorite ? '自選' : '觀察') }}
                    </th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">註記</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">刪除</th>
                  </tr>
                </thead>
                <tbody class="text-gray-800 text-base">
                  <tr
                    v-for="(stock, idx) in section.stocks"
                    :key="stock.stock_code"
                    class="border-b block md:table-row mb-2 md:mb-0 shadow-lg md:shadow-none rounded-lg md:rounded-none hover:bg-gray-50"
                  >
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center text-gray-500 font-semibold">
                      <span class="md:hidden font-semibold float-left">#</span>{{ idx + 1 }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-mono font-bold text-gray-900">
                      <span class="md:hidden font-semibold float-left">代號</span>{{ stock.stock_code }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold text-gray-900 whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">名稱</span>{{ stock.stock_name }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold bg-blue-50 md:bg-blue-100">
                      <span class="md:hidden font-semibold float-left">{{ formatCDate(section.latestDate) }}價</span>{{ stock.latest_closing_price }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold">
                      <span class="md:hidden font-semibold float-left">{{ formatCDate(section.latestDate) }}量</span>{{ stock.latest_trade_volume !== undefined && stock.latest_trade_volume !== null && stock.latest_trade_volume !== 'N/A' ? Math.floor(stock.latest_trade_volume).toLocaleString() : 'N/A' }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">均線趨勢</span>
                      <span :class="getMaTrendClass(stock.ma_tone)" class="px-2 py-0.5 rounded text-xs sm:text-sm font-bold inline-block">
                        {{ stock.ma_trend || '資料不足' }}
                      </span>
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center">
                      <span class="md:hidden font-semibold float-left">技術訊號</span>
                      <div v-if="stock.signals && stock.signals.length > 0" class="flex flex-wrap gap-1 justify-end md:justify-center">
                        <span
                          v-for="sig in stock.signals"
                          :key="sig.label"
                          :class="sig.tone === 'bull' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'"
                          class="px-1.5 py-0.5 rounded text-xs sm:text-sm font-semibold whitespace-nowrap"
                        >
                          {{ sig.label }}
                        </span>
                      </div>
                      <span v-else class="text-gray-400 text-sm">-</span>
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold" :class="{ flash: stock.isFlashing }">
                      <span class="md:hidden font-semibold float-left">即時價</span>{{ formatPrice(stock.realtimePrice) }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold" :class="[getDiffClass(stock.realtimeDiffRatio), { flash: stock.isFlashing }]">
                      <span class="md:hidden font-semibold float-left">即時%</span>{{ stock.realtimeDiffRatio && stock.realtimeDiffRatio !== '-' ? stock.realtimeDiffRatio + '%' : '-' }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold" :class="{ flash: stock.isFlashing }">
                      <span class="md:hidden font-semibold float-left">即時量</span>{{ formatVolume(stock.realtimeVolume) }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">取得量價</span>
                      <button
                        @click="getRealtimePrice(stock)"
                        :class="['text-white', 'font-bold', 'py-1', 'px-2.5', 'rounded-lg', 'text-xs', 'transition', 'duration-300', stock.isFetchingPrice ? 'bg-yellow-500' : 'bg-gray-500 hover:bg-gray-600']"
                      >
                        連線
                      </button>
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">K線</span>
                      <a
                        :href="`https://tw.stock.yahoo.com/quote/${stock.stock_code}${section.yahooSuffix}/technical-analysis`"
                        target="_blank"
                        class="text-blue-500 hover:underline text-xs font-semibold"
                      >K-Line</a>
                    </td>
                    <td v-if="showAddToObserve || showAddToFavorite" class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">{{ showAddToObserve && showAddToFavorite ? '自選/觀察' : (showAddToFavorite ? '自選' : '觀察') }}</span>
                      <div class="inline-flex gap-1">
                        <button
                          v-if="showAddToFavorite"
                          @click="toggleFavorite(stock.stock_code)"
                          :class="favStocks.has(stock.stock_code) ? 'bg-red-500 hover:bg-red-600' : 'bg-green-500 hover:bg-green-600'"
                          class="text-white font-bold py-1 px-2 rounded text-xs transition"
                        >
                          {{ favStocks.has(stock.stock_code) ? '已自選' : '自選' }}
                        </button>
                        <button
                          v-if="showAddToObserve"
                          @click="toggleObserve(stock.stock_code)"
                          :class="obvStocks.has(stock.stock_code) ? 'bg-yellow-500 hover:bg-yellow-600' : 'bg-indigo-500 hover:bg-indigo-600'"
                          class="text-white font-bold py-1 px-2 rounded text-xs transition"
                        >
                          {{ obvStocks.has(stock.stock_code) ? '已觀察' : '觀察' }}
                        </button>
                      </div>
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center min-w-[110px]">
                      <span class="md:hidden font-semibold float-left">註記</span>
                      <input
                        type="text"
                        v-model="stock.note"
                        @change="updateStockNote(stock)"
                        class="w-full text-center bg-gray-100 border border-gray-200 rounded px-1.5 py-1 text-sm font-medium focus:bg-white focus:outline-none focus:border-blue-400"
                        placeholder="註記"
                      />
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">刪除</span>
                      <button
                        @click="removeStock(stock.stock_code)"
                        class="bg-red-500 hover:bg-red-600 text-white font-bold py-1 px-2.5 rounded text-xs transition"
                      >
                        刪除
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </template>
        </div>
      </div>
    </main>
    <AddStockModal
      :show="showAddStockModal"
      :select-only="true"
      @close="showAddStockModal = false"
      @stock-selected="handleStockSelected"
    />
    <footer />
  </div>
</template>

<script setup>
useHead({ title: '台股個股清單' });
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import AddStockModal from '~/components/AddStockModal.vue';

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  apiEndpoint: {
    type: String,
    required: true
  },
  addButtonText: {
    type: String,
    default: '加入股票'
  },
  showAddToObserve: {
    type: Boolean,
    default: false
  },
  showAddToFavorite: {
    type: Boolean,
    default: false
  },
  showExportImport: {
    type: Boolean,
    default: false
  },
  categoryGroup: {
    type: String,
    default: 'my_stocks'
  }
});

const router = useRouter();
const apiBase = useRuntimeConfig().public.apiBase;

const stocks = ref([]);
const isLoading = ref(true);
const errorMessage = ref('');
const twseDate = ref('');
const tpexDate = ref('');
const showAddStockModal = ref(false);
const fileInput = ref(null);
const obvStocks = ref(new Set());
const favStocks = ref(new Set());

const twseStocks = computed(() => stocks.value.filter(s => s.trade_market !== 'TPEX'));
const tpexStocks = computed(() => stocks.value.filter(s => s.trade_market === 'TPEX'));

const marketSections = computed(() => [
  { id: 'twse', title: 'TWSE 上市', stocks: twseStocks.value, latestDate: twseDate.value, yahooSuffix: '.TW' },
  { id: 'tpex', title: 'TPEX 上櫃', stocks: tpexStocks.value, latestDate: tpexDate.value, yahooSuffix: '.TWO' }
]);

const formatCDate = (dateStr) => {
  if (!dateStr) return '最新';
  const year = parseInt(dateStr.substring(0, 3), 10) + 1911;
  const month = dateStr.substring(3, 5);
  const day = dateStr.substring(5, 7);
  return `${year}-${month}-${day}`;
};

const formatPrice = (price) => {
  if (price === undefined || price === null || price === '' || price === '-') return '-';
  if (isNaN(price)) return price;
  return parseFloat(price).toFixed(2);
};

const formatVolume = (volume) => {
  if (volume === undefined || volume === null || volume === '' || volume === '-') return '-';
  const num = parseInt(volume, 10);
  return isNaN(num) ? '-' : num.toLocaleString();
};

const getDiffClass = (diff) => {
  const val = parseFloat(diff);
  if (isNaN(val)) return 'text-gray-700';
  if (val > 0) return 'text-red-500';
  if (val < 0) return 'text-green-500';
  return 'text-gray-700';
};

const getMaTrendClass = (tone) => {
  if (tone === 'bull') return 'bg-red-500 text-white';
  if (tone === 'bull-soft') return 'bg-red-100 text-red-700';
  if (tone === 'bear') return 'bg-green-600 text-white';
  if (tone === 'bear-soft') return 'bg-green-100 text-green-700';
  return 'bg-gray-100 text-gray-600';
};

const fetchStocks = async () => {
  isLoading.value = true;
  errorMessage.value = '';
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const headers = { Authorization: `Bearer ${token}` };

    const listRes = await fetch(`${apiBase}${props.apiEndpoint}`, { headers });
    if (!listRes.ok) throw new Error('無法取得股票清單');

    const rawItems = await listRes.json();
    if (!Array.isArray(rawItems) || rawItems.length === 0) {
      stocks.value = [];
      return;
    }

    const stockCodes = rawItems.map(item => item.stock_code);

    const [infoRes, statusRes, notesRes] = await Promise.all([
      fetch(`${apiBase}/api/twstock/stock_info_batch`, {
        method: 'POST',
        headers: { ...headers, 'Content-Type': 'application/json' },
        body: JSON.stringify({ stock_codes: stockCodes })
      }),
      fetch(`${apiBase}/api/twstock/stocks_status_batch`, {
        method: 'POST',
        headers: { ...headers, 'Content-Type': 'application/json' },
        body: JSON.stringify({ stock_codes: stockCodes })
      }),
      fetch(`${apiBase}/users/me/stock_notes`, { headers })
    ]);

    const stockInfoMap = {};
    if (infoRes.ok) {
      const infos = await infoRes.json();
      infos.forEach(info => {
        if (info) stockInfoMap[info.stock_code] = info;
      });
    }

    const statusMap = statusRes.ok ? await statusRes.json() : {};

    const noteMap = {};
    if (notesRes.ok) {
      const notes = await notesRes.json();
      if (Array.isArray(notes)) {
        notes.forEach(n => { noteMap[n.stock_code] = n.note; });
      }
    }

    if (props.showAddToObserve) {
      try {
        const obvRes = await fetch(`${apiBase}/users/me/observe`, { headers });
        if (obvRes.ok) {
          const obvData = await obvRes.json();
          obvStocks.value = new Set(obvData.map(item => item.stock_code));
        }
      } catch (e) {
        console.error('Failed to fetch observe list', e);
      }
    }

    if (props.showAddToFavorite) {
      try {
        const favRes = await fetch(`${apiBase}/users/me/favorites`, { headers });
        if (favRes.ok) {
          const favData = await favRes.json();
          favStocks.value = new Set(favData.map(item => item.stock_code));
        }
      } catch (e) {
        console.error('Failed to fetch favorite list', e);
      }
    }

    const twseCodes = [];
    const tpexCodes = [];
    rawItems.forEach(item => {
      const info = stockInfoMap[item.stock_code];
      if (info && info.trade_market === 'TPEX') {
        tpexCodes.push(item.stock_code);
      } else {
        twseCodes.push(item.stock_code);
      }
    });

    const latestDataMap = {};
    const batchRequests = [];
    if (twseCodes.length > 0) {
      batchRequests.push(
        fetch(`${apiBase}/api/twstock/latest_twse_batch`, {
          method: 'POST',
          headers: { ...headers, 'Content-Type': 'application/json' },
          body: JSON.stringify({ stock_codes: twseCodes })
        })
          .then(res => res.ok ? res.json() : null)
          .then(data => {
            if (data) {
              twseDate.value = data.twse_date || '';
              Object.assign(latestDataMap, data.results || {});
            }
          })
          .catch(err => console.error('Failed to fetch latest_twse_batch', err))
      );
    }
    if (tpexCodes.length > 0) {
      batchRequests.push(
        fetch(`${apiBase}/api/twstock/latest_tpex_batch`, {
          method: 'POST',
          headers: { ...headers, 'Content-Type': 'application/json' },
          body: JSON.stringify({ stock_codes: tpexCodes })
        })
          .then(res => res.ok ? res.json() : null)
          .then(data => {
            if (data) {
              tpexDate.value = data.tpex_date || '';
              Object.assign(latestDataMap, data.results || {});
            }
          })
          .catch(err => console.error('Failed to fetch latest_tpex_batch', err))
      );
    }

    await Promise.all(batchRequests);

    stocks.value = rawItems.map(item => {
      const info = stockInfoMap[item.stock_code];
      const st = statusMap[item.stock_code] || {};
      const latest = latestDataMap[item.stock_code];
      return {
        ...item,
        stock_name: info ? info.stock_name : 'N/A',
        trade_market: info ? info.trade_market : 'TWSE',
        latest_closing_price: latest ? latest.closing_price : (st.closing_price ?? 'N/A'),
        latest_trade_volume: latest ? latest.trade_volume : (st.trade_volume ?? null),
        ma_trend: st.ma_trend || '資料不足',
        ma_tone: st.ma_tone || 'neutral',
        signals: st.signals || [],
        realtimePrice: item.realtime_price || '',
        realtimeDiffRatio: '',
        realtimeVolume: '',
        isFetchingPrice: false,
        isFlashing: false,
        note: noteMap[item.stock_code] || ''
      };
    });
  } catch (error) {
    console.error('Error fetching stocks:', error);
    errorMessage.value = error.message || '載入股票資料失敗';
  } finally {
    isLoading.value = false;
  }
};

const handleStockSelected = async (stock) => {
  try {
    const token = localStorage.getItem('authToken');
    const response = await fetch(`${apiBase}${props.apiEndpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({ stock_code: stock.stock_code })
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || '加入失敗');
    }

    fetchStocks();
  } catch (error) {
    alert(error.message);
  }
};

const removeStock = async (stockCode) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }

    const response = await fetch(`${apiBase}${props.apiEndpoint}/${stockCode}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` }
    });

    if (!response.ok) throw new Error('刪除失敗');

    stocks.value = stocks.value.filter(s => s.stock_code !== stockCode);
  } catch (error) {
    console.error('Error removing stock:', error);
    alert('刪除失敗');
  }
};

const toggleObserve = async (stockCode) => {
  const token = localStorage.getItem('authToken');
  if (!token) { router.push('/login'); return; }
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  if (obvStocks.value.has(stockCode)) {
    try {
      await fetch(`${apiBase}/users/me/observe/${stockCode}`, { method: 'DELETE', headers });
      obvStocks.value.delete(stockCode);
      obvStocks.value = new Set(obvStocks.value);
    } catch (e) { console.error(e); }
  } else {
    try {
      await fetch(`${apiBase}/users/me/observe`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ stock_code: String(stockCode) })
      });
      obvStocks.value.add(stockCode);
      obvStocks.value = new Set(obvStocks.value);
    } catch (e) { console.error(e); }
  }
};

const toggleFavorite = async (stockCode) => {
  const token = localStorage.getItem('authToken');
  if (!token) { router.push('/login'); return; }
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  if (favStocks.value.has(stockCode)) {
    try {
      await fetch(`${apiBase}/users/me/favorites/${stockCode}`, { method: 'DELETE', headers });
      favStocks.value.delete(stockCode);
      favStocks.value = new Set(favStocks.value);
    } catch (e) { console.error(e); }
  } else {
    try {
      await fetch(`${apiBase}/users/me/favorites`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ stock_code: String(stockCode) })
      });
      favStocks.value.add(stockCode);
      favStocks.value = new Set(favStocks.value);
    } catch (e) { console.error(e); }
  }
};

const updateRealtimePriceInDB = async (stock) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token || isNaN(parseFloat(stock.realtimePrice))) return;
    await fetch(`${apiBase}${props.apiEndpoint}/${stock.stock_code}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({
        realtime_price: parseFloat(stock.realtimePrice)
      })
    });
  } catch (error) {
    console.error('Error updating real-time price in DB:', error);
  }
};

const getRealtimePrice = async (stock) => {
  const target = stocks.value.find(s => s.stock_code === stock.stock_code);
  if (!target) return;

  target.isFetchingPrice = true;
  const market = target.trade_market === 'TPEX' ? 'otc' : 'tse';
  const url = `${apiBase}/api/twstock/realtime/${market}_${target.stock_code}.tw`;

  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error('Network response was not ok');
    const data = await response.json();
    if (data.msgArray && data.msgArray.length > 0) {
      const info = data.msgArray[0];
      if (info.z !== '-') {
        target.realtimePrice = info.z;
        if (info.y && info.y !== '-') {
          const z = parseFloat(info.z);
          const y = parseFloat(info.y);
          target.realtimeDiffRatio = (((z - y) / y) * 100).toFixed(2);
        } else {
          target.realtimeDiffRatio = '-';
        }
        await updateRealtimePriceInDB(target);
      } else {
        target.realtimeDiffRatio = '-';
      }
      target.realtimeVolume = info.v;
      target.isFlashing = true;
      setTimeout(() => { target.isFlashing = false; }, 500);
    }
  } catch (error) {
    console.error('Realtime fetch error:', error);
    target.realtimePrice = '錯誤';
  } finally {
    setTimeout(() => { target.isFetchingPrice = false; }, 500);
  }
};

const fetchRealtimePricesForAllStocks = async () => {
  for (const stock of stocks.value) {
    await getRealtimePrice(stock);
    await new Promise(resolve => setTimeout(resolve, 150));
  }
};

const updateStockNote = async (stock) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const response = await fetch(`${apiBase}/users/me/stock_notes`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({
        stock_code: stock.stock_code,
        note: stock.note || ''
      })
    });
    if (!response.ok) throw new Error('Failed to save note');
  } catch (error) {
    console.error('Error saving note:', error);
  }
};

const exportList = () => {
  const codes = stocks.value.map(s => ({
    stock_code: s.stock_code,
    observePrice: s.observe_price || 0,
    note: s.note
  }));
  const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(codes, null, 2));
  const downloadAnchorNode = document.createElement('a');
  downloadAnchorNode.setAttribute('href', dataStr);
  downloadAnchorNode.setAttribute('download', 'observe_stocks.json');
  document.body.appendChild(downloadAnchorNode);
  downloadAnchorNode.click();
  downloadAnchorNode.remove();
};

const triggerImportList = () => {
  if (fileInput.value) {
    fileInput.value.click();
  }
};

const importList = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = async (e) => {
    try {
      const contents = e.target.result;
      let importData = [];

      try {
        const parsed = JSON.parse(contents);
        if (Array.isArray(parsed)) {
          if (typeof parsed[0] === 'string') {
            importData = parsed.map(code => ({ stock_code: code }));
          } else if (parsed[0] && parsed[0].stock_code) {
            importData = parsed;
          }
        }
      } catch (jsonError) {
        const codes = contents.split(/[\r\n,]+/).map(s => s.trim()).filter(s => s);
        importData = codes.map(code => ({ stock_code: code }));
      }

      if (importData.length === 0) {
        alert('未找到股票資料');
        return;
      }

      const token = localStorage.getItem('authToken');
      if (!token) {
        router.push('/login');
        return;
      }

      let addedCount = 0;
      isLoading.value = true;
      for (const item of importData) {
        const code = item.stock_code;
        if (!code) continue;

        if (!stocks.value.some(s => s.stock_code === code)) {
          try {
            const response = await fetch(`${apiBase}${props.apiEndpoint}`, {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json',
                Authorization: `Bearer ${token}`
              },
              body: JSON.stringify({ stock_code: code })
            });
            if (response.ok) addedCount++;
          } catch (err) {
            console.error(`Failed to add ${code}`, err);
          }
        }

        if (item.note !== undefined && item.note !== null) {
          try {
            await fetch(`${apiBase}/users/me/stock_notes`, {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json',
                Authorization: `Bearer ${token}`
              },
              body: JSON.stringify({ stock_code: code, note: item.note })
            });
          } catch (err) {
            console.error(`Failed to update note for ${code}`, err);
          }
        }
      }
      alert(`成功處理匯入資料（包含 ${addedCount} 檔新股票）`);
      fetchStocks();
    } catch (err) {
      console.error('Error reading file:', err);
      alert('讀取檔案失敗');
    } finally {
      event.target.value = null;
    }
  };
  reader.readAsText(file);
};

onMounted(() => {
  fetchStocks();
});

watch(
  () => props.apiEndpoint,
  () => {
    fetchStocks();
  }
);
</script>

<style scoped>
@keyframes flash {
  0%, 100% {
    background-color: transparent;
  }
  50% {
    background-color: #fef08a;
  }
}
.flash {
  animation: flash 0.5s ease-in-out;
}
</style>
