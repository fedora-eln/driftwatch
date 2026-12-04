<template>
  <div class="flex flex-wrap items-center gap-2">
    <span class="mr-1 text-sm text-cr-muted">Columns:</span>
    <button
      v-for="distro in distros"
      :key="distro.key"
      type="button"
      :class="[
        'cursor-pointer rounded-full border px-3 py-1 text-sm font-semibold transition',
        visible.has(distro.key)
          ? 'border-transparent bg-cr-primary text-white'
          : 'border-cr-border-light bg-white text-cr-muted hover:border-cr-border hover:text-cr-text',
      ]"
      @click="toggle(distro.key)"
    >
      {{ distro.label }}
    </button>
  </div>
</template>

<script setup>
defineProps({
  distros: { type: Array, required: true },
  visible: { type: Set, required: true },
});

const emit = defineEmits(["toggle"]);

function toggle(key) {
  emit("toggle", key);
}
</script>
