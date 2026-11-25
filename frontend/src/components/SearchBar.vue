<template>
  <div style="flex: 1; position: relative">
    <input
      class="search-input"
      type="text"
      placeholder="Search packages... (e.g. curl, openssl, python)"
      v-model="query"
      @input="onInput"
      @focus="showResults = results.length > 0"
      @blur="hideResultsDelayed"
    />
    <div v-if="showResults && results.length > 0" class="search-results">
      <div
        v-for="result in results"
        :key="result.id"
        class="search-result-item"
        @mousedown.prevent="selectResult(result)"
      >
        <div class="search-result-name">{{ result.name }}</div>
        <div class="search-result-meta">
          {{ result.latest_version || "unknown version" }}
          <span v-if="result.homepage"> · {{ result.homepage }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { searchPackages } from "../composables/useApi.js";

const emit = defineEmits(["select"]);

const query = ref("");
const results = ref([]);
const showResults = ref(false);
let debounceTimer = null;

function onInput() {
  clearTimeout(debounceTimer);
  const q = query.value.trim();
  if (q.length < 2) {
    results.value = [];
    showResults.value = false;
    return;
  }
  debounceTimer = setTimeout(async () => {
    try {
      const data = await searchPackages(q);
      results.value = data.results;
      showResults.value = data.results.length > 0;
    } catch {
      results.value = [];
    }
  }, 300);
}

function selectResult(result) {
  emit("select", result);
  query.value = "";
  results.value = [];
  showResults.value = false;
}

function hideResultsDelayed() {
  setTimeout(() => {
    showResults.value = false;
  }, 200);
}
</script>
