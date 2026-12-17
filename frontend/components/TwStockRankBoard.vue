<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen flex flex-col">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-2 sm:px-4 md:px-6 pb-6 pt-0 flex-grow">
      <div class="h-9" aria-hidden="true"></div>
      <div class="bg-white p-4 rounded-lg shadow-xl">
        <TwStockCategoryBar group="rank" />
        <div class="flex flex-col sm:flex-row justify-between items-center mb-4 gap-3">
          <h1 class="text-2xl sm:text-3xl md:text-4xl font-extrabold text-gray-900">
            {{ title }}
          </h1>
          <div class="flex flex-wrap items-center gap-3">
            <select v-model="selectedFile" @change="fetchRankStocks" class="p-2 border rounded-lg text-gray-700 font-bold bg-white">
              <option disabled value="">請選擇日期</option>
              <option v-for="file in rankFiles" :key="file" :value="file">
                {{ file.replace(filePrefix, '').replace('.json', '') }}
              </option>
            </select>
            <button
              @click="fetchRealtimePricesForAllStocks"
              class="px-4 py-2 bg-green-600 text-white font-semibold rounded-lg shadow-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-400"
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
        <div v-if="!isLoading && rankStocks.length === 0 && !errorMessage" class="mt-6 text-center text-gray-600">
          目前沒有排行資料
        </div>

        <div v-if="!isLoading && rankStocks.length > 0" class="space-y-8 mt-6">
          <template v-for="section in marketSections" :key="section.id">
            <div v-if="section.stocks.length > 0" class="overflow-x-auto">
              <h2 class="text-2xl font-bold text-gray-800 mb-3">
                {{ section.title }}
                <span class="text-sm font-normal text-gray-500 ml-2">(總計: {{ section.stocks.length }} 檔)</span>
              </h2>
              <table class="min-w-full bg-white">
                <thead class="bg-gray-800 text-white hidden md:table-header-group">
                  <tr>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">#</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">代號</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">名稱</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ rankDate || '上榜日' }}價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ rankDate || '上榜日' }}量</th>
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
                  <tr
                    v-for="stock in section.stocks"
                    :key="stock.stock_code"
                    class="border-b block md:table-row mb-2 md:mb-0 shadow-lg md:shadow-none rounded-lg md:rounded-none hover:bg-gray-50"
                  >
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center text-gray-500 font-semibold"><span class="md:hidden font-semibold float-left">排名</span>{{ stock.rank }}</td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-mono font-bold text-gray-900"><span class="md:hidden font-semibold float-left">代號</span>{{ stock.stock_code }}</td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold text-gray-900 whitespace-nowrap"><span class="md:hidden font-semibold float-left">名稱</span>{{ stock.stock_name }}</td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold bg-red-50 md:bg-red-100"><span class="md:hidden font-semibold float-left">{{ rankDate || '上榜日' }}價</span>{{ stock.closing_price }}</td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold"><span class="md:hidden font-semibold float-left">{{ rankDate || '上榜日' }}量</span>{{ Math.floor(stock.trade_volume).toLocaleString() }}</td>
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
                        {{ stock.ma_trend }}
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
          </template>
        </div>
      </div>
    </main>
    <footer />
  </div>
</template>

<script setup>
useHead({ title: '台股交易排行' });
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const props = defineProps({
  rankFolder: {
    type: String,
    required: true
  },
  fileListEndpoint: {
    type: String,
    required: true
  },
  filePrefix: {
    type: String,
    required: true
  },
  title: {
    type: String,
    required: true
  }
});

const router = useRouter();
const apiBase = useRuntimeConfig().public.apiBase;

const rankFiles = ref([]);
const selectedFile = ref('');
const rankDate = ref('');
const rankStocks = ref([]);
const isLoading = ref(true);
const errorMessage = ref('');
const twseDate = ref('');
const tpexDate = ref('');

const favStocks = ref(new Set());
const obvStocks = ref(new Set());

const twseStocks = computed(() => rankStocks.value.filter(s => s.trade_market !== 'TPEX'));
const tpexStocks = computed(() => rankStocks.value.filter(s => s.trade_market === 'TPEX'));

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

const fetchUserLists = async (token) => {
  const headers = { Authorization: `Bearer ${token}` };
  try {
    const [favRes, obvRes] = await Promise.all([
      fetch(`${apiBase}/users/me/favorites`, { headers }),
      fetch(`${apiBase}/users/me/observe`, { headers })
    ]);
    if (favRes.ok) {
      const data = await favRes.json();
      favStocks.value = new Set(data.map(item => item.stock_code));
    }
    if (obvRes.ok) {
      const data = await obvRes.json();
      obvStocks.value = new Set(data.map(item => item.stock_code));
    }
  } catch (e) {
    console.error('Failed to fetch user lists:', e);
  }
};

const fetchRankFiles = async () => {
  try {
    const response = await fetch(`${apiBase}${props.fileListEndpoint}`);
    if (response.ok) {
      rankFiles.value = await response.json();
      if (rankFiles.value.length > 0) {
        selectedFile.value = rankFiles.value[0];
        await fetchRankStocks();
      } else {
        isLoading.value = false;
      }
    } else {
      isLoading.value = false;
    }
  } catch (error) {
    console.error('Failed to fetch rank files:', error);
    isLoading.value = false;
  }
};

const fetchRankStocks = async () => {
  if (!selectedFile.value) return;
  isLoading.value = true;
  errorMessage.value = '';
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }

    const res = await fetch(`${apiBase}/api/twstock/rank_detail/${props.rankFolder}/${encodeURIComponent(selectedFile.value)}`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!res.ok) throw new Error('Failed to load rank details');
    const detailData = await res.json();
    rankDate.value = detailData.rank_date || '';

    let stocks = (detailData.stocks || []).map(s => ({
      ...s,
      latest_closing_price: 'N/A',
      latest_trade_volume: null,
      realtimePrice: '',
      realtimeDiffRatio: '',
      realtimeVolume: '',
      isFetchingPrice: false,
      isFlashing: false,
      note: ''
    }));

    const twseCodes = stocks.filter(s => s.trade_market !== 'TPEX').map(s => s.stock_code);
    const tpexCodes = stocks.filter(s => s.trade_market === 'TPEX').map(s => s.stock_code);
    const latestDataMap = {};
    const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

    const tasks = [];
    if (twseCodes.length > 0) {
      tasks.push(
        fetch(`${apiBase}/api/twstock/latest_twse_batch`, {
          method: 'POST',
          headers,
          body: JSON.stringify({ stock_codes: twseCodes })
        }).then(async r => {
          if (r.ok) {
            const d = await r.json();
            twseDate.value = d.twse_date || '';
            Object.assign(latestDataMap, d.results || {});
          }
        }).catch(err => console.error('latest_twse_batch error:', err))
      );
    }
    if (tpexCodes.length > 0) {
      tasks.push(
        fetch(`${apiBase}/api/twstock/latest_tpex_batch`, {
          method: 'POST',
          headers,
          body: JSON.stringify({ stock_codes: tpexCodes })
        }).then(async r => {
          if (r.ok) {
            const d = await r.json();
            tpexDate.value = d.tpex_date || '';
            Object.assign(latestDataMap, d.results || {});
          }
        }).catch(err => console.error('latest_tpex_batch error:', err))
      );
    }

    const notesPromise = fetch(`${apiBase}/users/me/stock_notes`, {
      headers: { Authorization: `Bearer ${token}` }
    }).then(async r => (r.ok ? await r.json() : [])).catch(() => []);

    const [_, notesData] = await Promise.all([Promise.all(tasks), notesPromise]);
    const noteMap = notesData.reduce((acc, n) => {
      acc[n.stock_code] = n.note;
      return acc;
    }, {});

    rankStocks.value = stocks.map(s => {
      const latest = latestDataMap[s.stock_code];
      return {
        ...s,
        latest_closing_price: latest ? latest.closing_price : 'N/A',
        latest_trade_volume: latest ? latest.trade_volume : null,
        note: noteMap[s.stock_code] || ''
      };
    });
  } catch (err) {
    errorMessage.value = err.message;
  } finally {
    isLoading.value = false;
  }
};

const getRealtimePrice = async (stock) => {
  const target = rankStocks.value.find(s => s.stock_code === stock.stock_code);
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
  for (const stock of rankStocks.value) {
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

onMounted(() => {
  const token = localStorage.getItem('authToken');
  if (!token) {
    router.push('/login');
    return;
  }
  fetchUserLists(token);
  fetchRankFiles();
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
