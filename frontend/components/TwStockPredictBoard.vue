<template>
  <div class="min-h-screen bg-gray-100 text-gray-900 font-sans flex flex-col">
    <navbar />

    <main class="container mx-auto mt-1 mb-10 px-2 sm:px-4 md:px-6 pb-6 pt-0 flex-grow">
        <div class="h-9" aria-hidden="true"></div>
        <div class="space-y-6">
        <div class="bg-white p-4 rounded-2xl shadow-xl border border-gray-200">
          <TwStockCategoryBar group="predict" />
          <!-- Header Section -->
          <header class="text-center space-y-2">
            <h1 class="text-3xl md:text-5xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600 tracking-tight">
              {{ title }}
            </h1>
            <p v-if="subtitle" class="text-gray-600 text-base md:text-lg">
              {{ subtitle }}
            </p>
          </header>
        </div>

        <!-- History Panel Section -->
        <div class="bg-white rounded-2xl p-6 shadow-xl border border-gray-200">
          <div class="flex flex-col md:flex-row items-center gap-4 justify-between">
            <div class="flex-1 w-full relative">
              <label for="historySelect" class="block text-sm font-medium text-gray-700 mb-2">檢視歷史預測紀錄</label>
              <div class="relative">
                <select
                  id="historySelect"
                  v-model="selectedHistoryDate"
                  class="w-full bg-white border border-gray-300 text-gray-900 text-base rounded-xl focus:ring-blue-500 focus:border-blue-500 block p-3 pr-10 appearance-none transition-colors"
                  :disabled="isLoadingPredict"
                >
                  <option disabled value="">請選擇歷史交易日...</option>
                  <option v-for="date in historyDates" :key="date" :value="date">
                    {{ date }}
                  </option>
                </select>
                <div class="pointer-events-none absolute inset-y-0 right-0 flex items-center px-4 text-gray-500">
                  <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
                </div>
              </div>
            </div>

            <div class="flex flex-wrap gap-3 w-full md:w-auto mt-2 md:mt-7">
              <button
                @click="loadHistory"
                :disabled="!selectedHistoryDate || isLoadingPredict"
                class="flex-1 md:flex-none px-6 py-3 bg-gradient-to-r from-gray-600 to-gray-700 hover:from-gray-500 hover:to-gray-600 text-white font-bold rounded-xl shadow-md transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                <svg v-if="isLoadingPredict" class="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span>{{ isLoadingPredict ? '載入中...' : '載入紀錄' }}</span>
              </button>
              <button
                @click="fetchRealtimePricesForAllStocks"
                :disabled="stockData.length === 0"
                class="flex-1 md:flex-none px-6 py-3 bg-green-600 hover:bg-green-700 text-white font-bold rounded-xl shadow-md transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                更新即時量價
              </button>
            </div>
          </div>
        </div>

        <!-- Error State -->
        <div v-if="errorMessage" class="bg-red-50 border-l-4 border-red-500 p-4 rounded-r-lg shadow-sm">
          <p class="text-red-700 font-medium">{{ errorMessage }}</p>
        </div>

        <!-- Market Tables (TWSE & TPEX) -->
        <div v-if="!isLoadingPredict && stockData.length > 0" class="space-y-8">
          <template v-for="section in marketSections" :key="section.id">
            <div v-if="section.stocks.length > 0" :id="section.id" class="bg-white p-4 rounded-lg shadow-xl">
              <h2 class="text-2xl font-bold text-gray-800 mb-4">
                {{ section.title }}
                <span class="text-sm font-normal text-gray-500 ml-2">(總計: {{ section.stocks.length }} 檔)</span>
              </h2>
              <div class="overflow-x-auto">
                <table class="min-w-full bg-white">
                  <thead class="bg-gray-800 text-white hidden md:table-header-group">
                    <tr>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">#</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">代號</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">名稱</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ signalDate }}價</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ signalDate }}量</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ formatCDate(section.latestDate) }}價</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ formatCDate(section.latestDate) }}量</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">累計%</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">均線趨勢</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">技術訊號</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時價</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時%</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時量</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">取得量價</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">K線</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">自選/觀察</th>
                      <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">註記</th>
                    </tr>
                  </thead>
                  <tbody class="text-gray-800 text-base">
                    <tr v-for="(stock, idx) in section.stocks" :key="stock.stock_code" class="border-b block md:table-row mb-2 md:mb-0 shadow-lg md:shadow-none rounded-lg md:rounded-none hover:bg-gray-50">
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center text-gray-500 font-semibold"><span class="md:hidden font-semibold float-left">#</span>{{ idx + 1 }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-mono font-bold text-gray-900"><span class="md:hidden font-semibold float-left">代號</span>{{ stock.stock_code }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold text-gray-900 whitespace-nowrap"><span class="md:hidden font-semibold float-left">名稱</span>{{ stock.stock_name }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold bg-red-50 md:bg-red-100"><span class="md:hidden font-semibold float-left">{{ signalDate }}價</span>{{ stock.closing_price }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold"><span class="md:hidden font-semibold float-left">{{ signalDate }}量</span>{{ Math.floor(stock.trade_volume).toLocaleString() }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold bg-blue-50 md:bg-blue-100"><span class="md:hidden font-semibold float-left">{{ formatCDate(section.latestDate) }}價</span>{{ stock.latest_closing_price }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold"><span class="md:hidden font-semibold float-left">{{ formatCDate(section.latestDate) }}量</span>{{ stock.latest_trade_volume !== undefined && stock.latest_trade_volume !== null ? Math.floor(stock.latest_trade_volume).toLocaleString() : 'N/A' }}</td>
                      <td
                        class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold"
                        :class="getDiffClass(calculatePricePercentage(stock))"
                      >
                        <span class="md:hidden font-semibold float-left">累計%</span>{{ calculatePricePercentage(stock) }}{{ calculatePricePercentage(stock) !== 'N/A' ? '%' : '' }}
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
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold" :class="{ 'flash': stock.isFlashing }"><span class="md:hidden font-semibold float-left">即時價</span>{{ formatPrice(stock.realtimePrice) }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold" :class="[getDiffClass(stock.realtimeDiffRatio), { 'flash': stock.isFlashing }]"><span class="md:hidden font-semibold float-left">即時%</span>{{ stock.realtimeDiffRatio && stock.realtimeDiffRatio !== '-' ? stock.realtimeDiffRatio + '%' : '-' }}</td>
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold" :class="{ 'flash': stock.isFlashing }"><span class="md:hidden font-semibold float-left">即時量</span>{{ formatVolume(stock.realtimeVolume) }}</td>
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
                      <td class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                        <span class="md:hidden font-semibold float-left">自選/觀察</span>
                        <div class="inline-flex gap-1">
                          <button
                            @click="toggleFavorite(stock.stock_code)"
                            :class="favStocks.has(stock.stock_code) ? 'bg-red-500 hover:bg-red-600' : 'bg-green-500 hover:bg-green-600'"
                            class="text-white font-bold py-1 px-2 rounded text-xs transition"
                          >
                            {{ favStocks.has(stock.stock_code) ? '已自選' : '自選' }}
                          </button>
                          <button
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
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </template>
      </div>
        </div>
    </main>

    <footer />
  </div>
</template>

<script setup>
useHead({ title: '台股選股' });
import { ref, computed, onMounted } from 'vue';
import { useNuxtApp } from '#app';

const props = defineProps({
  predictKey: {
    type: String,
    required: true
  },
  title: {
    type: String,
    required: true
  },
  subtitle: {
    type: String,
    default: ''
  }
});

const { $axios } = useNuxtApp();
const apiBase = useRuntimeConfig().public.apiBase;

const historyDates = ref([]);
const selectedHistoryDate = ref('');
const signalDate = ref('');
const isLoadingPredict = ref(false);
const errorMessage = ref('');
const stockData = ref([]);
const twseDate = ref('');
const tpexDate = ref('');

const favStocks = ref(new Set());
const obvStocks = ref(new Set());

const twseStocks = computed(() => stockData.value.filter(s => s.trade_market !== 'TPEX'));
const tpexStocks = computed(() => stockData.value.filter(s => s.trade_market === 'TPEX'));

const marketSections = computed(() => [
  { id: 'twse', title: 'TWSE 上市選股', stocks: twseStocks.value, latestDate: twseDate.value, yahooSuffix: '.TW' },
  { id: 'tpex', title: 'TPEX 上櫃選股', stocks: tpexStocks.value, latestDate: tpexDate.value, yahooSuffix: '.TWO' }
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

const calculatePricePercentage = (stock) => {
  const latestPrice = parseFloat(stock.latest_closing_price);
  const closingPrice = parseFloat(stock.closing_price);
  if (isNaN(latestPrice) || isNaN(closingPrice) || closingPrice === 0) return 'N/A';
  return (((latestPrice - closingPrice) / closingPrice) * 100).toFixed(2);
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

const fetchHistoryDates = async () => {
  try {
    const response = await $axios.get(`/api/twstock_predict${props.predictKey}_history_dates`);
    historyDates.value = response.data || [];
    if (historyDates.value.length > 0) {
      selectedHistoryDate.value = historyDates.value[0];
      await loadHistory();
    } else {
      errorMessage.value = '目前尚無預測歷史紀錄。';
    }
  } catch (error) {
    console.error('Failed to fetch history dates:', error);
    errorMessage.value = '無法取得預測歷史日期。';
  }
};

const loadHistory = async () => {
  if (!selectedHistoryDate.value) return;

  isLoadingPredict.value = true;
  errorMessage.value = '';
  stockData.value = [];

  try {
    const detailRes = await $axios.get(`/api/twstock/predict_detail/${props.predictKey}/${selectedHistoryDate.value}`);
    signalDate.value = detailRes.data?.signal_date || selectedHistoryDate.value;
    let stocks = (detailRes.data?.stocks || []).map(stock => ({
      ...stock,
      latest_closing_price: 'N/A',
      latest_trade_volume: 0,
      realtimePrice: '',
      realtimeDiffRatio: '',
      realtimeVolume: '',
      isFetchingPrice: false,
      isFlashing: false
    }));

    if (stocks.length === 0) {
      errorMessage.value = '此交易日的歷史紀錄中沒有符合的股票資料。';
      return;
    }

    const token = localStorage.getItem('authToken');
    const headers = token ? { Authorization: `Bearer ${token}` } : {};
    const twseCodes = stocks.filter(s => s.trade_market !== 'TPEX').map(s => s.stock_code);
    const tpexCodes = stocks.filter(s => s.trade_market === 'TPEX').map(s => s.stock_code);

    const latestDataMap = {};
    const noteMap = {};
    const batchRequests = [];

    if (token) {
      batchRequests.push(
        $axios.get('/users/me/stock_notes', { headers })
          .then(res => {
            if (Array.isArray(res.data)) {
              res.data.forEach(n => { noteMap[n.stock_code] = n.note; });
            }
          })
          .catch(err => console.error('Failed to fetch stock notes:', err))
      );
    }

    if (twseCodes.length > 0) {
      batchRequests.push(
        $axios.post('/api/twstock/latest_twse_batch', { stock_codes: twseCodes }, { headers })
          .then(res => {
            if (res.data) {
              twseDate.value = res.data.twse_date || '';
              Object.assign(latestDataMap, res.data.results || {});
            }
          })
          .catch(err => console.error('Failed to fetch latest_twse_batch:', err))
      );
    }

    if (tpexCodes.length > 0) {
      batchRequests.push(
        $axios.post('/api/twstock/latest_tpex_batch', { stock_codes: tpexCodes }, { headers })
          .then(res => {
            if (res.data) {
              tpexDate.value = res.data.tpex_date || '';
              Object.assign(latestDataMap, res.data.results || {});
            }
          })
          .catch(err => console.error('Failed to fetch latest_tpex_batch:', err))
      );
    }

    await Promise.all(batchRequests);

    stockData.value = stocks.map(stock => {
      const latest = latestDataMap[stock.stock_code];
      return {
        ...stock,
        latest_closing_price: latest ? latest.closing_price : 'N/A',
        latest_trade_volume: latest ? latest.trade_volume : null,
        note: noteMap[stock.stock_code] || ''
      };
    });
  } catch (error) {
    console.error('Failed to load history:', error);
    errorMessage.value = '載入歷史紀錄失敗。';
  } finally {
    isLoadingPredict.value = false;
  }
};

const getRealtimePrice = async (stock) => {
  const stockToUpdate = stockData.value.find(s => s.stock_code === stock.stock_code);
  if (!stockToUpdate) return;

  stockToUpdate.isFetchingPrice = true;
  const market = stockToUpdate.trade_market === 'TPEX' ? 'otc' : 'tse';
  const url = `${apiBase}/api/twstock/realtime/${market}_${stockToUpdate.stock_code}.tw`;

  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error('Network response was not ok');
    const data = await response.json();
    if (data.msgArray && data.msgArray.length > 0) {
      const stockInfo = data.msgArray[0];
      if (stockInfo.z !== '-') {
        stockToUpdate.realtimePrice = stockInfo.z;
        if (stockInfo.y && stockInfo.y !== '-') {
          const z = parseFloat(stockInfo.z);
          const y = parseFloat(stockInfo.y);
          stockToUpdate.realtimeDiffRatio = (((z - y) / y) * 100).toFixed(2);
        } else {
          stockToUpdate.realtimeDiffRatio = '-';
        }
      } else {
        stockToUpdate.realtimeDiffRatio = '-';
      }
      stockToUpdate.realtimeVolume = stockInfo.v;
      stockToUpdate.isFlashing = true;
      setTimeout(() => { stockToUpdate.isFlashing = false; }, 500);
    }
  } catch (error) {
    console.error('Realtime price fetch error:', error);
    stockToUpdate.realtimePrice = '錯誤';
  } finally {
    setTimeout(() => { stockToUpdate.isFetchingPrice = false; }, 500);
  }
};

const fetchRealtimePricesForAllStocks = async () => {
  for (const stock of stockData.value) {
    await getRealtimePrice(stock);
    await new Promise(resolve => setTimeout(resolve, 150));
  }
};

const updateStockNote = async (stock) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    await $axios.post('/users/me/stock_notes', {
      stock_code: stock.stock_code,
      note: stock.note || ''
    }, {
      headers: { Authorization: `Bearer ${token}` }
    });
  } catch (error) {
    console.error('Error saving note:', error);
  }
};

const fetchUserLists = async () => {
  const token = localStorage.getItem('authToken');
  if (!token) return;
  const headers = { Authorization: `Bearer ${token}` };
  try {
    const [favRes, obvRes] = await Promise.all([
      $axios.get('/users/me/favorites', { headers }),
      $axios.get('/users/me/observe', { headers })
    ]);
    if (favRes.data) {
      favStocks.value = new Set(favRes.data.map(item => item.stock_code));
    }
    if (obvRes.data) {
      obvStocks.value = new Set(obvRes.data.map(item => item.stock_code));
    }
  } catch (e) {
    console.error('Failed to fetch user lists', e);
  }
};

const toggleFavorite = async (stockCode) => {
  const token = localStorage.getItem('authToken');
  if (!token) { alert('請先登入'); return; }
  const headers = { Authorization: `Bearer ${token}` };
  if (favStocks.value.has(stockCode)) {
    try {
      await $axios.delete(`/users/me/favorites/${stockCode}`, { headers });
      favStocks.value.delete(stockCode);
      favStocks.value = new Set(favStocks.value);
    } catch (e) { console.error(e); }
  } else {
    try {
      await $axios.post('/users/me/favorites', { stock_code: String(stockCode) }, { headers });
      favStocks.value.add(stockCode);
      favStocks.value = new Set(favStocks.value);
    } catch (e) { console.error(e); }
  }
};

const toggleObserve = async (stockCode) => {
  const token = localStorage.getItem('authToken');
  if (!token) { alert('請先登入'); return; }
  const headers = { Authorization: `Bearer ${token}` };
  if (obvStocks.value.has(stockCode)) {
    try {
      await $axios.delete(`/users/me/observe/${stockCode}`, { headers });
      obvStocks.value.delete(stockCode);
      obvStocks.value = new Set(obvStocks.value);
    } catch (e) { console.error(e); }
  } else {
    try {
      await $axios.post('/users/me/observe', { stock_code: String(stockCode) }, { headers });
      obvStocks.value.add(stockCode);
      obvStocks.value = new Set(obvStocks.value);
    } catch (e) { console.error(e); }
  }
};

onMounted(() => {
  fetchHistoryDates();
  fetchUserLists();
});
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
