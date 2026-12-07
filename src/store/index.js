import { createStore } from "vuex";

import { apiService } from "@/service/api";

const readSessionToken = () => {
  try {
    return sessionStorage.getItem("google-id-token") || "";
  } catch (_error) {
    return "";
  }
};

const emptyUserData = () => ({
  courses: [],
  records: [],
  learningPlans: [],
  achievements: [],
});

const extractMaterialIds = (markdown) => {
  const ids = new Set();
  const pattern = /\[[^\]]+\]\((https?:\/\/[^\s)]+)\)/g;
  let match = pattern.exec(String(markdown || ""));
  while (match) {
    ids.add(match[1]);
    match = pattern.exec(String(markdown || ""));
  }
  return ids;
};

export default createStore({
  state: {
    auth: {
      ready: false,
      loading: false,
      token: readSessionToken(),
      user: null,
      error: "",
    },
    ...emptyUserData(),
    learningPlan: null,
    toastNotice: null,
    syncError: "",
  },
  getters: {
    isAuthenticated: (state) => Boolean(state.auth.user),
  },
  mutations: {
    setAuthLoading(state, loading) {
      state.auth.loading = loading;
      state.auth.error = "";
    },
    setSession(state, { token, data }) {
      const learningPlans = Array.isArray(data.learningPlans)
        ? [...data.learningPlans].sort(
            (a, b) =>
              new Date(b.updatedAt || b.created_at || 0) -
              new Date(a.updatedAt || a.created_at || 0)
          )
        : [];
      state.auth = {
        ready: true,
        loading: false,
        token,
        user: data.user || null,
        error: "",
      };
      state.courses = Array.isArray(data.courses) ? data.courses : [];
      state.records = Array.isArray(data.records) ? data.records : [];
      state.learningPlans = learningPlans;
      state.learningPlan = learningPlans[0] || null;
      state.achievements = Array.isArray(data.achievements)
        ? data.achievements
        : [];
      state.syncError = "";
    },
    setAuthError(state, message) {
      state.auth.ready = true;
      state.auth.loading = false;
      state.auth.error = message;
    },
    clearSession(state) {
      state.auth = {
        ready: true,
        loading: false,
        token: "",
        user: null,
        error: "",
      };
      Object.assign(state, emptyUserData());
      state.learningPlan = null;
      state.toastNotice = null;
      state.syncError = "";
    },
    setLearningPlan(state, plan) {
      state.learningPlan = plan;
      if (plan) {
        const planId = plan._id || plan.id;
        const existingIndex = state.learningPlans.findIndex((item) => {
          const existingId = item._id || item.id;
          return Boolean(planId && existingId === planId);
        });
        const updatedPlans = [...state.learningPlans];
        if (existingIndex >= 0) updatedPlans.splice(existingIndex, 1);
        state.learningPlans = [plan, ...updatedPlans];
      }
    },
    deleteLearningPlan(
      state,
      {
        plan,
        deletedPlanId = "",
        removedAchievementIds = [],
        reassignedAchievements = [],
      }
    ) {
      const planId = String(
        deletedPlanId || plan?._id || plan?.id || ""
      ).trim();
      const planIndex = state.learningPlans.findIndex((item) => item === plan);
      let matchingPlanIndex = planIndex;
      if (matchingPlanIndex < 0 && planId) {
        matchingPlanIndex = state.learningPlans.findIndex(
          (item) => String(item._id || item.id || "").trim() === planId
        );
      }

      // Never let a missing ID match and remove every ID-less plan.
      if (matchingPlanIndex < 0) return;

      const [deletedPlan] = state.learningPlans.splice(matchingPlanIndex, 1);
      const materialIds = extractMaterialIds(deletedPlan.result);

      const removedIds = new Set(removedAchievementIds);
      const reassignedById = new Map(
        reassignedAchievements.map((item) => [item.id, item])
      );
      const remainingPlanForMaterial = (materialId) =>
        state.learningPlans.find((item) =>
          extractMaterialIds(item.result).has(materialId)
        );

      state.achievements = state.achievements.reduce((items, achievement) => {
        if (removedIds.has(achievement.id) || removedIds.has(achievement._id)) {
          return items;
        }

        const reassignment = reassignedById.get(achievement.id);
        if (reassignment) {
          items.push({ ...achievement, ...reassignment });
          return items;
        }

        const linkedToDeletedPlan =
          (planId && String(achievement.planId || "") === planId) ||
          (!achievement.planId &&
            achievement.topic === deletedPlan.topic &&
            materialIds.has(achievement.id));
        if (!linkedToDeletedPlan) {
          items.push(achievement);
          return items;
        }

        const remainingPlan = remainingPlanForMaterial(achievement.id);
        if (remainingPlan) {
          items.push({
            ...achievement,
            planId: String(remainingPlan._id || remainingPlan.id || ""),
            topic: remainingPlan.topic || achievement.topic,
          });
        }
        return items;
      }, []);

      state.learningPlan = state.learningPlans[0] || null;
    },
    completeMaterial(state, material) {
      if (state.achievements.some((item) => item.id === material.id)) return;

      const achievement = {
        ...material,
        completedAt: new Date().toISOString(),
      };
      state.achievements = [achievement, ...state.achievements];
      state.toastNotice = {
        id: `${Date.now()}-${Math.random()}`,
        type: "success",
        title: "成就解鎖",
        message: `恭喜完成「${material.title}」教材！`,
      };
    },
    showToast(state, notice) {
      state.toastNotice = {
        id: `${Date.now()}-${Math.random()}`,
        type: notice.type || "success",
        title: notice.title || "完成",
        message: notice.message || "",
      };
    },
    clearToast(state) {
      state.toastNotice = null;
    },
    setSyncError(state, message) {
      state.syncError = message;
    },
  },
  actions: {
    async restoreSession({ state, commit }) {
      if (state.auth.ready) return;
      const token = state.auth.token || readSessionToken();
      if (!token) {
        commit("clearSession");
        return;
      }

      commit("setAuthLoading", true);
      try {
        const data = await apiService.get("/me/data", token);
        commit("setSession", { token, data });
      } catch (error) {
        if (error.status === 401) {
          try {
            sessionStorage.removeItem("google-id-token");
          } catch (_storageError) {
            // The session still clears in memory if browser storage is unavailable.
          }
          commit("clearSession");
        } else {
          commit(
            "setAuthError",
            error.message || "無法載入 MongoDB 使用者資料。"
          );
        }
      }
    },
    async signInWithGoogle({ commit }, credential) {
      commit("setAuthLoading", true);
      try {
        const data = await apiService.post("/auth/google", { credential });
        try {
          sessionStorage.setItem("google-id-token", credential);
        } catch (_error) {
          // Keep the session in memory if browser storage is unavailable.
        }
        commit("setSession", { token: credential, data });
        commit("showToast", {
          title: "登入成功",
          message: "已載入你的學習資料。",
        });
        return data;
      } catch (error) {
        commit(
          "setAuthError",
          error.message || "Google 登入失敗，請再試一次。"
        );
        throw error;
      }
    },
    logout({ commit }) {
      try {
        sessionStorage.removeItem("google-id-token");
      } catch (_error) {
        // Clear the in-memory session even when browser storage is unavailable.
      }
      commit("clearSession");
    },
    async saveLearningPlan({ state, commit }, plan) {
      try {
        const savedPlan = await apiService.post(
          "/me/learning-plans",
          plan,
          state.auth.token
        );
        commit("setLearningPlan", savedPlan);
        commit("setSyncError", "");
        return savedPlan;
      } catch (error) {
        commit("setSyncError", error.message || "學習計畫尚未同步到 MongoDB。");
        return null;
      }
    },
    async deleteLearningPlan({ state, commit }, plan) {
      try {
        const planId = String(plan?._id || plan?.id || "").trim();
        if (!planId) {
          throw new Error("這份計劃缺少識別資訊，請重新載入計劃後再刪除。");
        }

        let result = {};
        if (!planId.startsWith("local-")) {
          result = await apiService.delete(
            `/me/learning-plans/${encodeURIComponent(planId)}`,
            state.auth.token
          );
          if (String(result.deletedPlanId || "") !== planId) {
            throw new Error("伺服器未確認刪除這份計劃，清單保持不變。");
          }
        }
        commit("deleteLearningPlan", {
          plan,
          deletedPlanId: planId,
          removedAchievementIds: result.removedAchievementIds || [],
          reassignedAchievements: result.reassignedAchievements || [],
        });
        commit("setSyncError", "");
        commit("showToast", {
          title: "計劃已刪除",
          message: "相關地圖與成就已同步更新。",
        });
        return true;
      } catch (error) {
        commit("setSyncError", error.message || "無法刪除學習計劃。");
        return false;
      }
    },
    async saveAchievement({ state, commit }, achievement) {
      try {
        await apiService.post(
          "/me/achievements",
          achievement,
          state.auth.token
        );
        commit("setSyncError", "");
        return true;
      } catch (error) {
        commit("setSyncError", error.message || "成就尚未同步到 MongoDB。");
        return false;
      }
    },
  },
});
