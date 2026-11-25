<template>
  <div v-if="packages.length === 0" class="empty-state">
    <p>Search for a package above to compare versions across distros.</p>
  </div>

  <table v-else class="version-table">
    <thead>
      <tr>
        <th>Package</th>
        <th>Upstream</th>
        <th v-for="distro in visibleDistros" :key="distro.key">
          {{ distro.label }}
        </th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="pkg in packages" :key="pkg.project_id">
        <td>{{ pkg.name }}</td>
        <td>{{ pkg.upstream_version || "—" }}</td>
        <td v-for="distro in visibleDistros" :key="distro.key">
          <template v-if="pkg.distros[distro.key]?.mapped">
            <span class="version-mapped">
              {{ pkg.distros[distro.key].version || "✓" }}
            </span>
            <br />
            <span
              v-if="pkg.distros[distro.key].distro_name"
              style="font-size: 10px; color: #64748b"
            >
              {{ pkg.distros[distro.key].distro_name }}
            </span>
          </template>
          <span v-else class="version-unavailable">—</span>
        </td>
      </tr>
    </tbody>
  </table>

  <div v-if="packages.length > 0" class="legend">
    <span><span class="legend-dot" style="background: #34d399"></span> Mapped</span>
    <span><span class="legend-dot" style="background: #64748b"></span> Not available</span>
  </div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  packages: { type: Array, required: true },
  distros: { type: Array, required: true },
  visible: { type: Set, required: true },
});

const visibleDistros = computed(() =>
  props.distros.filter((d) => props.visible.has(d.key)),
);
</script>
