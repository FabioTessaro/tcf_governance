<script setup lang="ts">
// The head of a governance page: its title (the page's h1), what the page is
// for, and its actions at the end. On phones the shell's title bar shows the
// title, so only the intro and the actions remain.
//
// TODO(core): a page head is the same in every app; a candidate for core's
// shared layout components (flagged in the phase 1 pull request).
defineProps<{ title: string; intro?: string }>();
</script>

<template>
  <header class="page-header">
    <div class="page-header-text">
      <h1 class="page-header-title">{{ title }}</h1>
      <p v-if="intro" class="page-header-intro">{{ intro }}</p>
    </div>
    <div v-if="$slots.actions" class="page-header-actions"><slot name="actions" /></div>
  </header>
</template>

<style scoped lang="scss" src="./PageHeader.scss"></style>
