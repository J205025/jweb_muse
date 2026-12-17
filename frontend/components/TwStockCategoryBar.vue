<template>
  <div v-if="group === 'my_stocks'" class="flex flex-wrap items-end gap-1 pl-2">
    <NuxtLink
      v-for="item in allItems"
      :key="item.to"
      :to="item.to"
      :class="
        isActive(item)
          ? 'bg-white text-blue-600 shadow-sm relative z-10 pb-2.5 -mb-px'
          : 'bg-gray-200 text-gray-600 hover:bg-gray-300 hover:text-gray-800'
      "
      class="px-4 py-2 rounded-t-lg text-sm font-bold transition whitespace-nowrap"
    >
      {{ item.label }}
    </NuxtLink>
  </div>
  <div v-else class="flex flex-wrap justify-between items-center gap-3 mb-5 pb-4 border-b border-gray-200">
    <div class="flex flex-wrap items-center gap-2">
      <NuxtLink
        v-for="item in allItems"
        :key="item.to"
        :to="item.to"
        :class="
          isActive(item)
            ? (item.tone === 'bear' ? 'bg-green-600 text-white' : 'bg-blue-600 text-white')
            : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
        "
        class="px-3 py-1.5 rounded-full text-sm font-semibold transition whitespace-nowrap"
      >
        {{ item.label }}
      </NuxtLink>
    </div>

    <button
      v-if="group === 'sectors'"
      @click="showAddSectorModal = true"
      class="px-3 py-1.5 rounded-full text-sm font-semibold bg-indigo-600 text-white hover:bg-indigo-700 transition whitespace-nowrap shadow-sm"
    >
      + 加入類股
    </button>

    <!-- 新增類股 Modal -->
    <div v-if="showAddSectorModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl max-w-sm w-full p-6 space-y-4">
        <h3 class="text-lg font-bold text-gray-900">新增自選類股</h3>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1">類股名稱</label>
          <input
            type="text"
            v-model="newSectorName"
            @keyup.enter="createSector"
            placeholder="例如：類股-重電"
            class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
          />
        </div>
        <p v-if="sectorError" class="text-xs text-red-600">{{ sectorError }}</p>
        <div class="flex justify-end gap-2">
          <button
            @click="closeModal"
            class="px-4 py-2 rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-800 text-sm font-semibold"
          >
            取消
          </button>
          <button
            @click="createSector"
            :disabled="isSubmitting || !newSectorName.trim()"
            class="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold"
          >
            {{ isSubmitting ? '新增中...' : '確認新增' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const props = defineProps({
  group: {
    type: String,
    required: true
  }
});

const route = useRoute();
const router = useRouter();
const apiBase = useRuntimeConfig().public.apiBase;

const customSectors = ref([]);
const showAddSectorModal = ref(false);
const newSectorName = ref('');
const sectorError = ref('');
const isSubmitting = ref(false);

const GROUPS = {
  my_stocks: [
    { label: '自選股清單', to: '/twstock/twstockfavlist' },
    { label: '觀察股清單', to: '/twstock/twstockobvlist' }
  ],
  sectors: [
    { label: '類股-PCB', to: '/twstock/twstockgruplist1' },
    { label: '類股-被動元件', to: '/twstock/twstockgruplist2' },
    { label: '類股-機器人', to: '/twstock/twstockgruplist3' },
    { label: '類股-輝達供應商', to: '/twstock/twstockgruplist4' },
    { label: '類股-台積電', to: '/twstock/twstockgruplist5' },
    { label: '類股-低軌衛星', to: '/twstock/twstockgruplist6' },
    { label: '類股-功率元件', to: '/twstock/twstockgruplist7' },
    { label: '類股-AI', to: '/twstock/twstockgruplist8' },
    { label: '類股-ETF', to: '/twstock/twstockgruplist9' },
    { label: '類股-矽光子', to: '/twstock/twstockgruplist10' },
    { label: '類股-TESLA', to: '/twstock/twstockgruplist11' }
  ],
  trade_info: [
    { label: '財富汪得福', to: '/twstock/twstockmemo1' }
  ],
  rank: [
    { label: '周轉率歷史', to: '/twstock/twstocklist_trrate' },
    { label: '成交量歷史', to: '/twstock/twstocklist_volume' },
    { label: '漲停歷史', to: '/twstock/twstocklist_uplimit' },
    { label: '漲幅1日排行', to: '/twstock/twstocklist_1dayup' },
    { label: '漲幅2日排行', to: '/twstock/twstocklist_2dayup' },
    { label: '漲幅3日排行', to: '/twstock/twstocklist_3dayup' },
    { label: '漲幅5日排行', to: '/twstock/twstocklist_5dayup' },
    { label: '跌幅1日排行', to: '/twstock/twstocklist_1daydown' },
    { label: '跌幅2日排行', to: '/twstock/twstocklist_2daydown' },
    { label: '跌幅3日排行', to: '/twstock/twstocklist_3daydown' },
    { label: '跌幅5日排行', to: '/twstock/twstocklist_5daydown' }
  ],
  predict: [
    { label: '爆量長紅突破', to: '/twstock/twstockpredicta' },
    { label: '布林通道突破', to: '/twstock/twstockpredictb' },
    { label: '均線糾結發動', to: '/twstock/twstockpredictc' },
    { label: '價格通道創高', to: '/twstock/twstockpredictd' },
    { label: 'RSI黃金交叉', to: '/twstock/twstockpredicte' },
    { label: 'RSI低檔', to: '/twstock/twstockpredictf' },
    { label: '近前高多頭股', to: '/twstock/twstockpredictl' },
    { label: '強勢股量縮回測', to: '/twstock/twstockpredictm' },
    { label: 'KD低檔金叉', to: '/twstock/twstockpredictn' },
    { label: '爆量長黑跌破', to: '/twstock/twstockpredicti', tone: 'bear' },
    { label: '布林通道跌破', to: '/twstock/twstockpredictj', tone: 'bear' },
    { label: '價格通道創低', to: '/twstock/twstockpredictg', tone: 'bear' },
    { label: 'RSI死亡交叉', to: '/twstock/twstockpredictk', tone: 'bear' },
    { label: 'RSI高檔', to: '/twstock/twstockpredicth', tone: 'bear' }
  ]
};

const allItems = computed(() => {
  const base = GROUPS[props.group] || [];
  if (props.group !== 'sectors') return base;
  const custom = customSectors.value.map(s => ({
    label: s.name,
    to: `/twstock/custom_sector?id=${s.id}`,
    customId: String(s.id)
  }));
  return [...base, ...custom];
});

const isActive = (item) => {
  if (item.customId) {
    return route.path === '/twstock/custom_sector' && String(route.query.id) === item.customId;
  }
  return route.path === item.to;
};

const fetchCustomSectors = async () => {
  if (props.group !== 'sectors') return;
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const res = await fetch(`${apiBase}/users/me/custom_sectors`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (res.ok) {
      customSectors.value = await res.json();
    }
  } catch (e) {
    console.error('Failed to fetch custom sectors:', e);
  }
};

const closeModal = () => {
  showAddSectorModal.value = false;
  newSectorName.value = '';
  sectorError.value = '';
};

const createSector = async () => {
  const name = newSectorName.value.trim();
  if (!name) return;
  isSubmitting.value = true;
  sectorError.value = '';
  try {
    const token = localStorage.getItem('authToken');
    if (!token) {
      router.push('/login');
      return;
    }
    const res = await fetch(`${apiBase}/users/me/custom_sectors`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({ name })
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || '新增類股失敗');
    }
    customSectors.value.push(data);
    closeModal();
    router.push(`/twstock/custom_sector?id=${data.id}`);
  } catch (e) {
    sectorError.value = e.message || '新增類股失敗';
  } finally {
    isSubmitting.value = false;
  }
};

onMounted(() => {
  fetchCustomSectors();
});
</script>
