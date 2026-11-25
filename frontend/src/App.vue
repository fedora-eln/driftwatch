<template>
  <div class="app">
    <div class="header">
      <h1>checkrel</h1>
      <SearchBar @select="addPackage" />
    </div>

    <DistroToggles
      v-if="distros.length > 0"
      :distros="distros"
      :visible="visibleDistros"
      @toggle="toggleDistro"
    />

    <div v-if="error" class="error-banner">{{ error }}</div>

    <VersionTable
      :packages="packages"
      :distros="distros"
      :visible="visibleDistros"
    />
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import SearchBar from "./components/SearchBar.vue";
import DistroToggles from "./components/DistroToggles.vue";
import VersionTable from "./components/VersionTable.vue";
import { comparePackage, getConfig } from "./composables/useApi.js";

const distros = ref([]);
const visibleDistros = reactive(new Set());
const packages = ref([]);
const error = ref(null);

onMounted(async () => {
  try {
    const config = await getConfig();
    distros.value = config.distros;
    config.distros.forEach((d) => visibleDistros.add(d.key));
  } catch (e) {
    error.value = `Failed to load config: ${e.message}`;
  }
});

function toggleDistro(key) {
  if (visibleDistros.has(key)) {
    visibleDistros.delete(key);
  } else {
    visibleDistros.add(key);
  }
}

async function addPackage(result) {
  // Avoid duplicates
  if (packages.value.some((p) => p.project_id === result.id)) return;

  error.value = null;
  try {
    const data = await comparePackage(result.id, result.name);
    packages.value.push(data);
  } catch (e) {
    error.value = `Failed to compare ${result.name}: ${e.message}`;
  }
}
</script>
