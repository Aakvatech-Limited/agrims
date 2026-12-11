import { createRouter, createWebHistory } from "vue-router";

const routes = [
  { path: "/", name: "Home", component: () => import("@/pages/Home.vue") },
  { path: "/field-work", name: "FieldWork", component: () => import("@/pages/FieldWorkForm.vue") },
  { path: "/harvest", name: "Harvest", component: () => import("@/pages/HarvestForm.vue") },
  { path: "/attendance", name: "Attendance", component: () => import("@/pages/AttendanceForm.vue") },
];

const router = createRouter({ history: createWebHistory("/field-capture"), routes });

router.beforeEach(() => {
  if (window.boot?.user === "Guest" && navigator.onLine) {
    window.location.href = "/login?redirect-to=/field-capture";
    return false;
  }
});

export default router;
