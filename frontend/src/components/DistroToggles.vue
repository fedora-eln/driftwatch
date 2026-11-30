<template>
  <div class="distro-toggles">
    <span class="label">Columns:</span>
    <button
      v-for="distro in distros"
      :key="distro.key"
      :class="['distro-pill', visible.has(distro.key) ? 'active' : 'inactive']"
      @click="toggle(distro.key)"
    >
      {{ distro.label }}
    </button>
  </div>
</template>

<script setup>
const props = defineProps({
  distros: { type: Array, required: true },
  visible: { type: Set, required: true },
});

const emit = defineEmits(["toggle"]);

function toggle(key) {
  emit("toggle", key);
}
</script>
