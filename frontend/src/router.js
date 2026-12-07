import { createRouter, createWebHashHistory } from "vue-router";

/** Path matching only — UI lives in App.vue via useRoute(). */
const Stub = { render: () => null };

const routes = [
  { path: "/", name: "report", component: Stub },
  { path: "/unmapped", name: "unmapped", component: Stub },
];

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
});
