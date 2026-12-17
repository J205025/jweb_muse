<template>
  <div class="flex flex-wrap gap-2 mb-6 pb-4 border-b border-gray-200">
    <NuxtLink
      v-for="item in items"
      :key="item.to"
      :to="item.to"
      :class="isActive(item.to) ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'"
      class="px-3 py-1.5 rounded-full text-sm font-semibold transition"
    >
      {{ item.label }}
    </NuxtLink>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  group: {
    type: String,
    required: true
  }
});

const route = useRoute();

const groups = {
  vocabulary: [
    { label: '我的單字', to: '/english/vocabulary_user' },
    { label: 'TOEFL', to: '/english/vocabulary_TOEFL' },
    { label: 'GRE', to: '/english/vocabulary_GRE' },
    { label: 'SAT', to: '/english/vocabulary_SAT' },
    { label: 'TOEIC', to: '/english/vocabulary_TOEIC' },
    { label: 'LIFE', to: '/english/vocabulary_LIFE' }
  ],
  lyrics: [
    { label: 'Daily', to: '/english/Lyrics_Daily' },
    { label: 'BBC', to: '/english/Lyrics_BBC' }
  ],
  podcast: [
    { label: 'Daily', to: '/english/podcast/https%3A%2F%2Ffeeds.simplecast.com%2F54nAGcIl' },
    { label: 'Economist', to: '/english/podcast/https%3A%2F%2Faccess.acast.com%2Frss%2Fec380acc-fe13-46a0-991f-a1e508d126f8' },
    { label: 'CNN 5 Things', to: '/english/podcast/https%3A%2F%2Ffeeds.megaphone.fm%2FWMHY2007701094' },
    { label: 'Meet the Press', to: '/english/podcast/https%3A%2F%2Fpodcastfeeds.nbcnews.com%2Fnbc-meet-the-press' }
  ]
};

const items = computed(() => groups[props.group] || []);

const isActive = (targetPath) => {
  try {
    return decodeURIComponent(route.path) === decodeURIComponent(targetPath);
  } catch {
    return route.path === targetPath;
  }
};
</script>
