<template>
  <div class="flex flex-wrap justify-between items-end gap-2">
    <div class="flex items-end gap-1 pl-2">
      <NuxtLink
        v-for="item in items"
        :key="item.to"
        :to="item.to"
        :class="
          route.path === item.to
            ? 'bg-white text-blue-600 shadow-sm relative z-10 pb-2.5 -mb-px'
            : 'bg-gray-200 text-gray-600 hover:bg-gray-300 hover:text-gray-800'
        "
        class="px-4 py-2 rounded-t-lg text-sm font-bold transition whitespace-nowrap"
      >
        {{ item.label }}
      </NuxtLink>
    </div>
    <div class="pb-1.5">
      <slot name="right" />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';

const props = defineProps({
  group: {
    type: String,
    required: true
  }
});

const route = useRoute();

const GROUPS = {
  pc: [
    { label: '電腦播放', to: '/player/pcplayer' },
    { label: '電腦歌單', to: '/player/pc_playlist' }
  ],
  pi: [
    { label: '音響播放', to: '/player/piplayer' },
    { label: '音響歌單', to: '/player/pi_playlist' }
  ]
};

const items = computed(() => GROUPS[props.group] || []);
</script>
