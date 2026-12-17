<!-- app.vue -->
<template>
  <div>
    <NuxtPage />
  </div>
</template>

<script setup>
useHead({
  titleTemplate: (titleChunk) => (titleChunk ? `${titleChunk}｜My Media Player` : 'My Media Player')
});
</script>
