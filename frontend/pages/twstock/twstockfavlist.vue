<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal min-h-screen flex flex-col">
    <navbar />
    <main class="container mx-auto mt-1 mb-10 px-2 sm:px-4 md:px-6 pb-6 pt-0 flex-grow">
      <TwStockCategoryBar group="my_stocks" />
      <div class="bg-white p-4 rounded-lg shadow-xl">
        <div class="flex flex-col sm:flex-row justify-between items-center mb-4 gap-3">
          <h1 class="text-2xl sm:text-3xl md:text-4xl font-extrabold text-gray-900">
            自選股清單
          </h1>
          <div class="flex flex-wrap items-center gap-2">
            <button
              @click="showAddStockModal = true"
              class="px-4 py-2 bg-indigo-600 text-white font-semibold rounded-lg shadow-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            >
              加入自選股
            </button>
            <button
              @click="fetchRealtimePricesForAllStocks"
              :disabled="favoriteStocks.length === 0"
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
        <div v-if="!isLoading && favoriteStocks.length === 0 && !errorMessage" class="mt-6 text-center text-gray-600">
          您的自選股清單是空的
        </div>

        <div v-if="!isLoading && favoriteStocks.length > 0" class="space-y-8 mt-6">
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
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ formatCDate(section.latestDate) }}價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">{{ formatCDate(section.latestDate) }}量</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">均線趨勢</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">技術訊號</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時%</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">即時量</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">取得量價</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">買進價格</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">買進數量</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">買進成本</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">損益</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">K線</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">註記</th>
                    <th class="text-center py-3 px-2 uppercase font-semibold text-sm whitespace-nowrap">操作</th>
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
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center">
                      <span class="md:hidden font-semibold float-left">買進價格</span>
                      <input
                        type="number"
                        step="0.01"
                        v-model.number="stock.purchasePrice"
                        @change="updateFavoriteStock(stock)"
                        class="w-20 text-center bg-gray-100 border border-gray-200 rounded px-1 py-1 text-sm font-medium md:mx-auto block ml-auto focus:bg-white focus:outline-none focus:border-blue-400"
                      />
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center">
                      <span class="md:hidden font-semibold float-left">買進數量</span>
                      <input
                        type="number"
                        v-model.number="stock.purchaseQuantity"
                        @change="updateFavoriteStock(stock)"
                        class="w-16 text-center bg-gray-100 border border-gray-200 rounded px-1 py-1 text-sm font-medium md:mx-auto block ml-auto focus:bg-white focus:outline-none focus:border-blue-400"
                      />
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center font-semibold whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">買進成本</span>{{ formatNumber(purchaseCost(stock)) }}
                    </td>
                    <td
                      class="py-2.5 px-2 block md:table-cell text-right md:text-center font-bold whitespace-nowrap"
                      :class="getDiffClass(profitAndLoss(stock))"
                    >
                      <span class="md:hidden font-semibold float-left">損益</span>{{ formatNumber(profitAndLoss(stock)) }}
                    </td>
                    <td class="py-2.5 px-2 block md:table-cell text-right md:text-center whitespace-nowrap">
                      <span class="md:hidden font-semibold float-left">K線</span>
                      <a
                        :href="`https://tw.stock.yahoo.com/quote/${stock.stock_code}${section.yahooSuffix}/technical-analysis`"
                        target="_blank"
                        class="text-blue-500 hover:underline text-xs font-semibold"
                      >K-Line</a>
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
                      <span class="md:hidden font-semibold float-left">操作</span>
                      <div class="inline-flex gap-1">
                        <button
                          @click="openSettleModal(stock)"
                          :disabled="!stock.purchasePrice || !stock.purchaseQuantity || stock.purchasePrice <= 0 || stock.purchaseQuantity <= 0"
                          class="bg-blue-500 hover:bg-blue-600 disabled:bg-gray-300 text-white font-bold py-1 px-2 rounded text-xs transition"
                        >
                          結算
                        </button>
                        <button
                          @click="removeFromFavorites(stock.stock_code)"
                          class="bg-red-500 hover:bg-red-600 text-white font-bold py-1 px-2 rounded text-xs transition"
                        >
                          刪除
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
                <tfoot class="bg-gray-200 font-bold hidden md:table-footer-group text-base">
                  <tr>
                    <td colspan="13" class="text-right py-3 px-2">總計</td>
                    <td class="text-center py-3 px-2">{{ formatNumber(section.totalCost) }}</td>
                    <td class="text-center py-3 px-2" :class="getDiffClass(section.totalProfitLoss)">
                      {{ formatNumber(section.totalProfitLoss) }}
                    </td>
                    <td colspan="3"></td>
                  </tr>
                </tfoot>
              </table>
              <div class="md:hidden mt-2 p-3 bg-gray-200 rounded-b-lg text-right text-sm">
                <div>
                  <span class="font-bold">總買進成本: </span>
                  <span class="font-bold">{{ formatNumber(section.totalCost) }}</span>
                </div>
                <div>
                  <span class="font-bold">總損益: </span>
                  <span class="font-bold" :class="getDiffClass(section.totalProfitLoss)">{{ formatNumber(section.totalProfitLoss) }}</span>
                </div>
              </div>
            </div>
          </template>
        </div>

        <!-- 交易歷史 (併自股票模擬交易) -->
        <section class="mt-12 pt-6 border-t border-gray-200">
          <h2 class="text-2xl font-bold text-gray-800 mb-4">交易歷史</h2>
          <div class="overflow-x-auto">
            <table class="min-w-full bg-white">
              <thead class="bg-gray-800 text-white hidden md:table-header-group">
                <tr>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">代號</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">名稱</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">買進日期</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">買進價格</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">賣出價格</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">成交張數</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">賣出日期</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">損益</th>
                  <th class="text-center py-3 px-3 uppercase font-semibold text-sm whitespace-nowrap">刪除</th>
                </tr>
              </thead>
              <tbody class="text-gray-800 text-base">
                <tr v-if="tradeHistory.length === 0">
                  <td colspan="9" class="text-center p-4 text-gray-500">沒有交易歷史記錄</td>
                </tr>
                <tr
                  v-for="tx in tradeHistory"
                  :key="tx.id"
                  class="border-b block md:table-row shadow-lg md:shadow-none rounded-lg md:rounded-none mb-2 md:mb-0 hover:bg-gray-50"
                >
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center font-mono font-bold text-gray-900">
                    <span class="md:hidden font-semibold float-left">代號</span>{{ tx.stock_code }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center font-bold text-gray-900">
                    <span class="md:hidden font-semibold float-left">名稱</span>{{ tx.stock_name }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center">
                    <span class="md:hidden font-semibold float-left">買進日期</span>{{ tx.buy_date }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center font-semibold">
                    <span class="md:hidden font-semibold float-left">買進價格</span>{{ tx.buy_price }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center font-semibold">
                    <span class="md:hidden font-semibold float-left">賣出價格</span>{{ tx.sell_price }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center font-semibold">
                    <span class="md:hidden font-semibold float-left">成交張數</span>{{ tx.quantity }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center">
                    <span class="md:hidden font-semibold float-left">賣出日期</span>{{ tx.sell_date }}
                  </td>
                  <td
                    class="py-2.5 px-3 block md:table-cell text-right md:text-center font-bold"
                    :class="getDiffClass(tx.profit_loss)"
                  >
                    <span class="md:hidden font-semibold float-left">損益</span>{{ formatNumber(Math.round(tx.profit_loss)) }}
                  </td>
                  <td class="py-2.5 px-3 block md:table-cell text-right md:text-center whitespace-nowrap">
                    <span class="md:hidden font-semibold float-left">刪除</span>
                    <button
                      @click="deleteTradeHistory(tx.id)"
                      class="bg-red-500 hover:bg-red-600 text-white font-bold py-1 px-2.5 rounded text-xs transition"
                    >
                      刪除
                    </button>
                  </td>
                </tr>
              </tbody>
              <tfoot class="bg-gray-200 hidden md:table-footer-group font-bold text-base">
                <tr>
                  <td colspan="7" class="text-right py-3 px-3">已實現損益:</td>
                  <td class="text-center py-3 px-3" :class="getDiffClass(totalRealizedProfitLoss)">
                    {{ formatNumber(Math.round(totalRealizedProfitLoss)) }}
                  </td>
                  <td></td>
                </tr>
              </tfoot>
            </table>
            <div class="md:hidden mt-2 p-3 bg-gray-200 rounded-b-lg text-right text-sm">
              <span class="font-bold">已實現損益: </span>
              <span class="font-bold" :class="getDiffClass(totalRealizedProfitLoss)">{{ formatNumber(Math.round(totalRealizedProfitLoss)) }}</span>
            </div>
          </div>
        </section>
      </div>
    </main>

    <!-- 結算寫入交易歷史 Modal -->
    <div v-if="settleTarget" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl max-w-md w-full p-6 space-y-4">
        <h3 class="text-xl font-bold text-gray-900">
          結算入交易歷史 — {{ settleTarget.stock_code }} {{ settleTarget.stock_name }}
        </h3>
        <div class="space-y-3 text-sm">
          <div>
            <label class="block font-semibold text-gray-700 mb-1">買進價格</label>
            <input type="number" step="0.01" v-model.number="settleForm.buy_price" class="w-full border rounded-lg px-3 py-2 bg-gray-50" />
          </div>
          <div>
            <label class="block font-semibold text-gray-700 mb-1">賣出價格</label>
            <input type="number" step="0.01" v-model.number="settleForm.sell_price" class="w-full border rounded-lg px-3 py-2" />
          </div>
          <div>
            <label class="block font-semibold text-gray-700 mb-1">成交張數</label>
            <input type="number" min="1" v-model.number="settleForm.quantity" class="w-full border rounded-lg px-3 py-2" />
          </div>
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button @click="settleTarget = null" class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 font-semibold">取消</button>
          <button @click="confirmSettle" class="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-semibold">確認寫入歷史</button>
        </div>
      </div>
    </div>

    <AddStockModal
      :show="showAddStockModal"
      @close="showAddStockModal = false"
      @stock-added="handleStockAdded"
    />
    <footer />
  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive } from 'vue';
import { useRouter } from 'vue-router';
import AddStockModal from '~/components/AddStockModal.vue';

const config = useRuntimeConfig();
const apiBase = config.public.apiBase;
const router = useRouter();

const showAddStockModal = ref(false);
const favoriteStocks = ref([]);
const tradeHistory = ref([]);
const isLoading = ref(false);
const errorMessage = ref('');
const twseDate = ref('');
const tpexDate = ref('');

const settleTarget = ref(null);
const settleForm = reactive({
  buy_price: 0,
  sell_price: 0,
  quantity: 1
});

const formatCDate = (cDate) => {
  if (!cDate) return '最新';
  const year = parseInt(cDate.substring(0, 3), 10) + 1911;
  const month = cDate.substring(3, 5);
  const day = cDate.substring(5, 7);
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

const formatNumber = (value) => {
  if (typeof value !== 'number' || isNaN(value)) return value;
  return value.toLocaleString();
};

const getDiffClass = (value) => {
  const num = parseFloat(value);
  if (isNaN(num)) return 'text-gray-700';
  if (num > 0) return 'text-red-500';
  if (num < 0) return 'text-green-500';
  return 'text-gray-700';
};

const getMaTrendClass = (tone) => {
  if (tone === 'bull') return 'bg-red-500 text-white';
  if (tone === 'bull-soft') return 'bg-red-100 text-red-700';
  if (tone === 'bear') return 'bg-green-600 text-white';
  if (tone === 'bear-soft') return 'bg-green-100 text-green-700';
  return 'bg-gray-100 text-gray-600';
};

const purchaseCost = (stock) => {
  if (!stock.purchasePrice || !stock.purchaseQuantity || stock.purchasePrice <= 0 || stock.purchaseQuantity <= 0) {
    return 0;
  }
  return Math.round(stock.purchasePrice * stock.purchaseQuantity * 1000 * 1.001425);
};

const profitAndLoss = (stock) => {
  const cost = purchaseCost(stock);
  if (cost === 0 || !stock.realtimePrice || stock.realtimePrice === '-' || isNaN(parseFloat(stock.realtimePrice))) {
    return 0;
  }
  const revenue = parseFloat(stock.realtimePrice) * stock.purchaseQuantity * 1000 * (1 - 0.001425 - 0.003);
  return Math.round(revenue - cost);
};

const twseStocks = computed(() => favoriteStocks.value.filter(s => s.trade_market !== 'TPEX'));
const tpexStocks = computed(() => favoriteStocks.value.filter(s => s.trade_market === 'TPEX'));

const twseTotalCost = computed(() => twseStocks.value.reduce((sum, s) => sum + purchaseCost(s), 0));
const twseTotalProfitLoss = computed(() => twseStocks.value.reduce((sum, s) => sum + profitAndLoss(s), 0));
const tpexTotalCost = computed(() => tpexStocks.value.reduce((sum, s) => sum + purchaseCost(s), 0));
const tpexTotalProfitLoss = computed(() => tpexStocks.value.reduce((sum, s) => sum + profitAndLoss(s), 0));

const marketSections = computed(() => [
  {
    id: 'twse',
    title: 'TWSE 上市',
    stocks: twseStocks.value,
    latestDate: twseDate.value,
    yahooSuffix: '.TW',
    totalCost: twseTotalCost.value,
    totalProfitLoss: twseTotalProfitLoss.value
  },
  {
    id: 'tpex',
    title: 'TPEX 上櫃',
    stocks: tpexStocks.value,
    latestDate: tpexDate.value,
    yahooSuffix: '.TWO',
    totalCost: tpexTotalCost.value,
    totalProfitLoss: tpexTotalProfitLoss.value
  }
]);

const totalRealizedProfitLoss = computed(() =>
  tradeHistory.value.reduce((sum, tx) => sum + (Number(tx.profit_loss) || 0), 0)
);

const handleStockAdded = () => {
  fetchFavoriteStocks();
};

const fetchTradeHistory = async () => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const response = await fetch(`${apiBase}/api/stock-sim/history`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (response.ok) {
      tradeHistory.value = await response.json();
    }
  } catch (error) {
    console.error('Error fetching trade history:', error);
  }
};

const deleteTradeHistory = async (historyId) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const response = await fetch(`${apiBase}/api/stock-sim/history/${historyId}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!response.ok) throw new Error('刪除交易歷史失敗');
    tradeHistory.value = tradeHistory.value.filter(tx => tx.id !== historyId);
  } catch (error) {
    console.error('Error deleting trade history:', error);
    alert(error.message || '刪除交易歷史失敗');
  }
};

const fetchFavoriteStocks = async () => {
  isLoading.value = true;
  errorMessage.value = '';
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const headers = { Authorization: `Bearer ${token}` };

    const response = await fetch(`${apiBase}/users/me/favorites`, { headers });
    if (!response.ok) throw new Error('無法取得自選股清單');

    const favorites = await response.json();
    if (!Array.isArray(favorites) || favorites.length === 0) {
      favoriteStocks.value = [];
      return;
    }

    const stockCodes = favorites.map(fav => fav.stock_code);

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

    const twseCodes = [];
    const tpexCodes = [];
    favorites.forEach(fav => {
      const info = stockInfoMap[fav.stock_code];
      if (info && info.trade_market === 'TPEX') {
        tpexCodes.push(fav.stock_code);
      } else {
        twseCodes.push(fav.stock_code);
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

    favoriteStocks.value = favorites.map(fav => {
      const info = stockInfoMap[fav.stock_code];
      const st = statusMap[fav.stock_code] || {};
      const latest = latestDataMap[fav.stock_code];
      return {
        ...fav,
        stock_name: info ? info.stock_name : 'N/A',
        trade_market: info ? info.trade_market : 'TWSE',
        latest_closing_price: latest ? latest.closing_price : (st.closing_price ?? 'N/A'),
        latest_trade_volume: latest ? latest.trade_volume : (st.trade_volume ?? null),
        ma_trend: st.ma_trend || '資料不足',
        ma_tone: st.ma_tone || 'neutral',
        signals: st.signals || [],
        realtimePrice: fav.realtime_price || '',
        realtimeDiffRatio: '',
        realtimeVolume: '',
        isFetchingPrice: false,
        isFlashing: false,
        purchasePrice: fav.purchase_price || 0,
        purchaseQuantity: fav.purchase_quantity || 0,
        note: noteMap[fav.stock_code] || ''
      };
    });
  } catch (error) {
    console.error('Error fetching favorite stocks:', error);
    errorMessage.value = error.message || '載入自選股資料失敗';
  } finally {
    isLoading.value = false;
  }
};

const removeFromFavorites = async (stockCode) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }

    const response = await fetch(`${apiBase}/users/me/favorites/${stockCode}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` }
    });

    if (!response.ok) throw new Error('刪除失敗');

    favoriteStocks.value = favoriteStocks.value.filter(s => s.stock_code !== stockCode);
  } catch (error) {
    console.error('Error removing from favorites:', error);
    alert('刪除失敗');
  }
};

const updateFavoriteStock = async (stock) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const response = await fetch(`${apiBase}/users/me/favorites/${stock.stock_code}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({
        purchase_price: stock.purchasePrice,
        purchase_quantity: stock.purchaseQuantity
      })
    });
    if (!response.ok) throw new Error('Failed to update favorite stock');
  } catch (error) {
    console.error('Error updating favorite stock:', error);
  }
};

const updateRealtimePriceInDB = async (stock) => {
  try {
    const token = localStorage.getItem('authToken');
    if (!token || isNaN(parseFloat(stock.realtimePrice))) return;
    await fetch(`${apiBase}/users/me/favorites/${stock.stock_code}`, {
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
  const target = favoriteStocks.value.find(s => s.stock_code === stock.stock_code);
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
        await updateRealtimePriceInDB(target);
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
  for (const stock of favoriteStocks.value) {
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

const openSettleModal = (stock) => {
  const defaultSell = !isNaN(parseFloat(stock.realtimePrice)) && parseFloat(stock.realtimePrice) > 0
    ? parseFloat(stock.realtimePrice)
    : (!isNaN(parseFloat(stock.latest_closing_price)) ? parseFloat(stock.latest_closing_price) : stock.purchasePrice);
  settleForm.buy_price = stock.purchasePrice;
  settleForm.sell_price = defaultSell;
  settleForm.quantity = stock.purchaseQuantity;
  settleTarget.value = stock;
};

const confirmSettle = async () => {
  if (!settleTarget.value) return;
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const response = await fetch(`${apiBase}/api/stock-sim/record_history`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({
        stock_code: settleTarget.value.stock_code,
        stock_name: settleTarget.value.stock_name,
        buy_price: settleForm.buy_price,
        sell_price: settleForm.sell_price,
        quantity: settleForm.quantity
      })
    });
    if (!response.ok) {
      const errData = await response.json();
      throw new Error(errData.detail || '寫入交易歷史失敗');
    }
    settleTarget.value = null;
    await fetchTradeHistory();
  } catch (error) {
    alert(error.message);
  }
};

onMounted(() => {
  const token = localStorage.getItem('authToken');
  if (!token) {
    router.push('/login');
    return;
  }
  fetchFavoriteStocks();
  fetchTradeHistory();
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
