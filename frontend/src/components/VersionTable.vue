<template>
  <div v-if="packages.length === 0" class="empty-state">
    <p>{{ emptyMessage }}</p>
  </div>

  <template v-else>
    <table class="version-table">
      <thead>
        <tr>
          <th>Package</th>
          <th>Upstream</th>
          <th v-for="distro in visibleDistros" :key="distro.key">
            {{ distro.label }}
          </th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="pkg in packages" :key="pkg.name">
          <td>{{ pkg.name }}</td>
          <td>{{ pkg.upstream || "—" }}</td>
          <td
            v-for="distro in visibleDistros"
            :key="distro.key"
            :class="versionClass(pkg.versions?.[distro.key], pkg.upstream)"
          >
            {{ pkg.versions?.[distro.key] ?? "—" }}
          </td>
          <td :class="statusClass(pkg.status)">{{ pkg.status }}</td>
        </tr>
      </tbody>
    </table>

    <div class="legend">
      <span
        ><span class="legend-dot" style="background: #34d399"></span> Current</span
      >
      <span
        ><span class="legend-dot" style="background: #fbbf24"></span> Behind</span
      >
      <span
        ><span class="legend-dot" style="background: #64748b"></span> Missing</span
      >
    </div>
  </template>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  packages: { type: Array, required: true },
  distros: { type: Array, required: true },
  visible: { type: Set, required: true },
  emptyMessage: { type: String, default: "No packages in report" },
});

const visibleDistros = computed(() =>
  props.distros.filter((d) => props.visible.has(d.key)),
);

function versionClass(version, upstream) {
  if (version == null || version === "") return "version-unavailable";
  if (upstream && version === upstream) return "version-current";
  return "version-behind";
}

function statusClass(status) {
  if (status === "current") return "version-current";
  if (status === "behind") return "version-behind";
  return "version-unavailable";
}
</script>
