import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/views/HomePage.vue";
import PlanPage from "@/components/PlanPage.vue";
import AchievementsPage from "@/views/AchievementsPage.vue";
import store from "@/store";

const routes = [
  {
    path: "/",
    name: "HomePage",
    component: HomePage,
  },
  {
    path: "/plan",
    name: "PlanPage",
    component: PlanPage,
    meta: { requiresAuth: true },
  },
  {
    path: "/learning-map",
    name: "LearningMapPage",
    component: () => import("@/views/LearningMapPage.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/achievements",
    name: "AchievementsPage",
    component: AchievementsPage,
    meta: { requiresAuth: true },
  },
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
});

router.beforeEach(async (to) => {
  if (!store.state.auth.ready) await store.dispatch("restoreSession");

  if (to.meta.requiresAuth && !store.getters.isAuthenticated) {
    return {
      name: "HomePage",
      query: { redirect: to.fullPath },
    };
  }

  return true;
});

export default router;
