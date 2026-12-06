import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/views/HomePage.vue";
import PlanPage from "@/components/PlanPage.vue";
import AchievementsPage from "@/views/AchievementsPage.vue";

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
  },
  {
    path: "/learning-map",
    name: "LearningMapPage",
    component: () => import("@/views/LearningMapPage.vue"),
  },
  {
    path: "/achievements",
    name: "AchievementsPage",
    component: AchievementsPage,
  },
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
});

export default router;
