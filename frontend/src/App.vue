<template>
  <div class="app">
    <header class="header">
      <h1>checkrel</h1>
      <input
        v-model="filter"
        type="search"
        placeholder="Filter packages…"
        class="search-input"
      />
    </header>

    <DistroToggles
      v-if="distros.length"
      :distros="distros"
      :visible="visibleDistros"
      @toggle="toggleDistro"
    />

    <div v-if="summary" class="summary">
      {{ summary.current }} current · {{ summary.behind }} behind ·
      {{ summary.unmapped }} unmapped · {{ summary.total }} total
    </div>

    <div v-if="error" class="error-banner">{{ error }}</div>
    <div v-else-if="loading">Loading report…</div>

    <VersionTable
      v-else
      :packages="filtered"
      :distros="distros"
      :visible="visibleDistros"
      :empty-message="
        packages.length === 0 ? 'No packages in report' : 'No matches'
      "
    />

  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import DistroToggles from "./components/DistroToggles.vue";
import VersionTable from "./components/VersionTable.vue";
import { getConfig, getReport } from "./composables/useApi.js";

const distros = ref([]);
const visibleDistros = reactive(new Set());
const packages = ref([]);
const summary = ref(null);
const filter = ref("");
const error = ref(null);
const loading = ref(true);

const filtered = computed(() => {
  const q = filter.value.trim().toLowerCase();
  if (!q) return packages.value;
  return packages.value.filter((p) => p.name.toLowerCase().includes(q));
});

onMounted(async () => {
  try {
    const config = await getConfig();
    distros.value = config.distros;
    config.distros.forEach((d) => {
      if (d.default_visible !== false) visibleDistros.add(d.key);
    });
    const report = await getReport();
    packages.value = report.packages;
    summary.value = report.summary;
  } catch (e) {
    error.value = e.message;
  } finally {
    loading.value = false;
  }
});

function toggleDistro(key) {
  if (visibleDistros.has(key)) visibleDistros.delete(key);
  else visibleDistros.add(key);
}
</script>
