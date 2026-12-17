<template>
  <EnglishVocabularyBoard :vocab-type="vocabType" />
</template>

<script setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute();
const ALLOWED_TYPES = ['user', 'TOEFL', 'GRE', 'SAT', 'TOEIC', 'LIFE'];

const vocabType = computed(() => {
  const raw = String(route.params.type || 'user');
  return ALLOWED_TYPES.includes(raw) ? raw : 'user';
});
</script>
