<template>
  <TwStockWatchBoard
    v-if="sectorId"
    :title="sectorName"
    :api-endpoint="`/users/me/custom_sectors/${sectorId}/stocks`"
    add-button-text="加入股票"
    category-group="sectors"
    :show-add-to-observe="true"
    :show-export-import="false"
  />
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute();
const apiBase = useRuntimeConfig().public.apiBase;

const sectorId = computed(() => route.query.id ? String(route.query.id) : '');
const sectorName = ref('自選類股');

const fetchSectorName = async () => {
  if (!sectorId.value) return;
  try {
    const token = localStorage.getItem('authToken');
    if (!token) return;
    const res = await fetch(`${apiBase}/users/me/custom_sectors`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (res.ok) {
      const list = await res.json();
      const found = list.find(s => String(s.id) === sectorId.value);
      sectorName.value = found ? found.name : '自選類股';
    }
  } catch (e) {
    console.error('Failed to fetch sector name:', e);
  }
};

onMounted(fetchSectorName);
watch(sectorId, fetchSectorName);
</script>
