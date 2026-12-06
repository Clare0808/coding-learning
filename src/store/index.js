import { createStore } from "vuex";

const readSavedLearningPlan = () => {
  try {
    return JSON.parse(localStorage.getItem("learning-plan") || "null");
  } catch (_error) {
    return null;
  }
};

export default createStore({
  state: {
    learningPlan: readSavedLearningPlan(),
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
  },
  actions: {},
  modules: {},
});
