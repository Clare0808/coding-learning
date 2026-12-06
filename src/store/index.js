import { createStore } from "vuex";

const readSavedLearningPlan = () => {
  try {
    return JSON.parse(localStorage.getItem("learning-plan") || "null");
  } catch (_error) {
    return null;
  }
};

const readSavedAchievements = () => {
  try {
    const saved = JSON.parse(
      localStorage.getItem("learning-achievements") || "[]"
    );
    return Array.isArray(saved) ? saved : [];
  } catch (_error) {
    return [];
  }
};

export default createStore({
  state: {
    learningPlan: readSavedLearningPlan(),
    achievements: readSavedAchievements(),
    achievementNotice: null,
  },
  getters: {},
  mutations: {
    setLearningPlan(state, plan) {
      state.learningPlan = plan;
      try {
        if (plan) localStorage.setItem("learning-plan", JSON.stringify(plan));
        else localStorage.removeItem("learning-plan");
      } catch (_error) {
        // The current session can still use the plan if storage is unavailable.
      }
    },
    completeMaterial(state, material) {
      if (state.achievements.some((item) => item.id === material.id)) return;

      const achievement = {
        ...material,
        completedAt: new Date().toISOString(),
      };
      state.achievements = [achievement, ...state.achievements];
      state.achievementNotice = achievement;
      try {
        localStorage.setItem(
          "learning-achievements",
          JSON.stringify(state.achievements)
        );
      } catch (_error) {
        // Keep the achievement available for the current session.
      }
    },
    clearAchievementNotice(state) {
      state.achievementNotice = null;
    },
  },
  actions: {},
  modules: {},
});
