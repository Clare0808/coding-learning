<template>
  <main class="achievements-page" :class="{ 'empty-state': !plans.length }">
    <section
      v-if="!plans.length"
      data-guide="achievement-content"
      class="empty-map-card"
    >
      <i class="fa-solid fa-trophy"></i>
      <h2>先建立一份學習計畫</h2>
    </section>

    <section v-else class="achievement-panel" aria-label="教材成就進度">
      <div class="achievement-workspace" data-guide="achievement-content">
        <nav class="achievement-plan-list" aria-label="學習計劃項目">
          <h3>我的學習計劃</h3>
          <button
            v-for="plan in plans"
            :key="planKey(plan)"
            class="achievement-plan-item"
            :class="{
              selected: selectedPlan && planKey(selectedPlan) === planKey(plan),
            }"
            type="button"
            @click="selectPlan(plan)"
          >
            <span class="plan-item-icon" aria-hidden="true">
              <i class="fa-solid fa-book-open"></i>
            </span>
            <span class="plan-item-copy">
              <strong>{{ plan.topic || "未命名計劃" }}</strong>
              <small
                >{{ achievementProgress(plan).completed }} /
                {{ achievementProgress(plan).total }} 項完成</small
              >
            </span>
          </button>
        </nav>

        <div class="achievement-content">
          <Transition name="achievement-materials" mode="out-in">
            <nav
              v-if="materials.length"
              :key="selectedPlan ? planKey(selectedPlan) : 'no-plan'"
              class="achievement-material-list"
              aria-label="此計劃的教材成就"
            >
              <button
                v-for="material in materials"
                :key="material.id"
                class="achievement-material-item"
                :class="{
                  completed: material.completed,
                  selected: selectedMaterial?.id === material.id,
                }"
                type="button"
                @click="selectMaterial(material)"
              >
                <span class="status-icon" aria-hidden="true">
                  {{ material.completed ? "✓" : "○" }}
                </span>
                <span class="material-copy">
                  <strong>{{ material.title }}</strong>
                  <small>{{ material.topic || "未分類教材" }}</small>
                </span>
                <span
                  class="status-badge"
                  :class="{ done: material.completed }"
                >
                  {{ material.completed ? "已完成" : "未完成" }}
                </span>
              </button>
            </nav>
          </Transition>

          <Transition name="achievement-detail" mode="out-in" appear>
            <article
              v-if="selectedMaterial"
              :key="`${planKey(selectedPlan)}-${selectedMaterial.id}`"
              class="achievement-detail"
            >
              <div
                class="detail-status"
                :class="{ completed: selectedMaterial.completed }"
              >
                <span aria-hidden="true">{{
                  selectedMaterial.completed ? "✓" : "○"
                }}</span>
                {{ selectedMaterial.completed ? "已完成" : "待探索" }}
              </div>
              <h3>{{ selectedMaterial.title }}</h3>
              <p class="detail-topic">
                {{ selectedMaterial.topic || "未分類教材" }}
              </p>
              <p class="detail-description">
                {{
                  selectedMaterial.completedAt
                    ? `完成時間：${formatDate(selectedMaterial.completedAt)}`
                    : "開啟教材連結後，系統會記錄這項成就。"
                }}
              </p>
              <a
                class="open-material"
                :href="selectedMaterial.href"
                target="_blank"
                rel="noopener noreferrer"
                @click="markMaterialComplete(selectedMaterial)"
              >
                開啟教材
              </a>
            </article>
            <div
              v-else
              key="empty-achievement-detail"
              class="empty-plan-achievements"
            >
              <h3>這份計劃還沒有教材成就</h3>
            </div>
          </Transition>
        </div>
      </div>
    </section>
  </main>
</template>

<script>
import { computed, ref } from "vue";
import { useStore } from "vuex";

function extractMaterials(markdown, topic, planId) {
  const links = [];
  const seen = new Set();
  const pattern = /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g;
  let match = pattern.exec(String(markdown || ""));

  while (match) {
    let href = match[2];
    try {
      href = new URL(href).href;
    } catch (_error) {
      // Keep the original URL if the browser cannot normalize it.
    }
    if (!seen.has(href)) {
      seen.add(href);
      links.push({
        id: href,
        href,
        title: match[1].replace(/\*\*/g, "").trim() || href,
        topic: topic || "",
        planId,
      });
    }
    match = pattern.exec(String(markdown || ""));
  }

  return links;
}

export default {
  name: "AchievementsPage",
  setup() {
    const store = useStore();
    const plans = computed(() => store.state.learningPlans);
    const achievements = computed(() => store.state.achievements);
    const planKey = (plan) =>
      String(
        plan._id ||
          plan.id ||
          `${plan.topic || "plan"}-${plan.updatedAt || plan.created_at || ""}`
      );
    const selectedPlanId = ref(
      plans.value.length ? planKey(plans.value[0]) : ""
    );
    const selectedPlan = computed(
      () =>
        plans.value.find((plan) => planKey(plan) === selectedPlanId.value) ||
        plans.value[0]
    );
    const materialsForPlan = (plan) => {
      if (!plan) return [];

      const planId = planKey(plan);
      const completedById = new Map(
        achievements.value.map((item) => [item.id, item])
      );
      const currentMaterials = extractMaterials(
        plan.result,
        plan.topic,
        planId
      ).map((material) => {
        const completed = completedById.get(material.id);
        return completed
          ? { ...material, ...completed, planId, completed: true }
          : { ...material, completed: false };
      });
      const currentIds = new Set(currentMaterials.map((item) => item.id));
      const recordedAchievements = achievements.value
        .filter((item) => {
          if (item.planId) return String(item.planId) === planId;
          return item.topic && item.topic === plan.topic;
        })
        .filter((item) => !currentIds.has(item.id))
        .map((item) => ({ ...item, completed: true }));

      return [...currentMaterials, ...recordedAchievements];
    };
    const materials = computed(() => materialsForPlan(selectedPlan.value));
    const selectedMaterialId = ref("");
    const selectPlan = (plan) => {
      selectedPlanId.value = planKey(plan);
      selectedMaterialId.value = "";
    };
    const selectedMaterial = computed(
      () =>
        materials.value.find(
          (material) => material.id === selectedMaterialId.value
        ) || materials.value[0]
    );
    const completedCount = computed(
      () => materials.value.filter((item) => item.completed).length
    );
    const achievementProgress = (plan) => {
      const items = materialsForPlan(plan);
      return {
        completed: items.filter((item) => item.completed).length,
        total: items.length,
      };
    };

    const selectMaterial = (material) => {
      selectedMaterialId.value = material.id;
    };

    const markMaterialComplete = (material) => {
      const alreadyCompleted = store.state.achievements.some(
        (item) => item.id === material.id
      );
      store.commit("completeMaterial", material);
      if (!alreadyCompleted) store.dispatch("saveAchievement", material);
    };

    const formatDate = (value) => {
      const date = new Date(value);
      return Number.isNaN(date.getTime())
        ? "日期未提供"
        : date.toLocaleString("zh-TW");
    };

    return {
      plans,
      selectedPlan,
      planKey,
      materials,
      selectedMaterial,
      completedCount,
      achievementProgress,
      selectPlan,
      selectMaterial,
      markMaterialComplete,
      formatDate,
    };
  },
};
</script>

<style lang="scss" scoped>
.achievements-page {
  display: flex;
  height: 100%;
  min-height: 0;
  flex-direction: column;
  overflow: auto;
  padding: 20px;
  color: #272b32;
  background: #f6f1e6;
}

.achievements-page.empty-state {
  padding: 20px;
}

.achievements-heading {
  display: flex;
  width: 100%;
  max-width: 1150px;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin: 0 auto 20px;
}

.achievements-page.empty-state .achievements-heading {
  margin-bottom: 15px;
}

.achievements-page.empty-state .achievements-heading h1 {
  color: #354d65;
  font-size: 24px;
}

.eyebrow {
  margin: 0 0 5px;
  color: #b9955d;
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.16em;
}

.achievements-heading h1 {
  margin: 0;
  font-size: 25px;
  line-height: 1.35;
}

.heading-copy {
  margin: 6px 0 0;
  color: #737b83;
  font-size: 12px;
}

.progress-card {
  display: flex;
  min-width: 160px;
  align-items: center;
  gap: 11px;
  padding: 12px 15px;
  border: 1px solid #e8d7b5;
  border-radius: 13px;
  background: #fffdf8;
}

.progress-medal {
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  border-radius: 11px;
  color: #fffdf8;
  background: #b9955d;
  font-size: 17px;
}

.progress-card div {
  display: flex;
  flex-direction: column;
}
.progress-card strong {
  color: #354d65;
  font-size: 15px;
  line-height: 1.3;
}
.progress-card span:last-child {
  color: #929895;
  font-size: 9px;
}

.achievement-panel {
  display: flex;
  width: 100%;
  max-width: 1150px;
  min-height: 0;
  flex: 1;
  flex-direction: column;
  margin: 0 auto;
  padding: 22px;
  border: 1px solid #e5dfd4;
  border-radius: 17px;
  background: #fffdf8;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
}

.empty-map-card {
  display: flex;
  min-height: 300px;
  flex: 1;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px;
  border: 1px solid #e5dfd4;
  border-radius: 17px;
  background: #fffdf8;
  text-align: center;
}

.empty-map-card h2 {
  margin: 15px 0 0;
  font-size: 16px;
}
.empty-map-card i {
  font-size: 36px;
}

.panel-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding-bottom: 17px;
  border-bottom: 1px solid #eee9df;
}

.panel-heading h2 {
  margin: 0;
  font-size: 15px;
}
.panel-heading p {
  margin: 4px 0 0;
  color: #929895;
  font-size: 10px;
}
.panel-icon {
  font-size: 24px;
}

.material-list {
  display: grid;
  gap: 10px;
  padding-top: 15px;
}

.material-item {
  display: flex;
  min-height: 68px;
  align-items: center;
  gap: 13px;
  padding: 11px 13px;
  border: 1px solid #eee9df;
  border-radius: 12px;
  background: #fffdf8;
  transition: border-color 0.18s ease, background 0.18s ease;
}

.material-item.completed {
  border-color: #d5e2d8;
  background: #f6faf6;
}

.status-icon {
  display: grid;
  width: 32px;
  height: 32px;
  flex: 0 0 32px;
  place-items: center;
  border: 1px solid #d9d9d1;
  border-radius: 10px;
  color: #a1a59f;
  background: #f5f3ed;
  font-size: 16px;
  font-weight: 750;
}

.completed .status-icon {
  border-color: #bed1c2;
  color: #63806e;
  background: #e6eee8;
}

.material-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 3px;
}
.material-copy strong {
  overflow: hidden;
  color: #354d65;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.material-copy span {
  overflow: hidden;
  color: #929895;
  font-size: 9px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 999px;
  color: #929895;
  background: #f1eee8;
  font-size: 9px;
  white-space: nowrap;
}

.status-badge.done {
  color: #63806e;
  background: #e6eee8;
}

.open-material {
  display: inline-flex;
  min-height: 32px;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 0 10px;
  border-radius: 8px;
  color: #fffdf8;
  background: #354d65;
  font-size: 10px;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
  transition: all 0.3s ease;
}

.open-material:hover {
  transform: translateY(-2px);
  background: #bad1e8;
  color: #272b32;
}

.achievement-workspace {
  display: grid;
  min-height: 0;
  flex: 1;
  grid-template-columns: minmax(190px, 0.78fr) minmax(210px, 1fr) minmax(
      240px,
      1.15fr
    );
  gap: 16px;
}

.achievement-content {
  display: contents;
}

.achievement-plan-list {
  display: grid;
  min-height: 0;
  align-content: start;
  gap: 7px;
  overflow: auto;
}

.achievement-plan-list h3 {
  margin: 0 0 3px;
  padding: 3px 5px 10px;
  border-bottom: 1px solid #eee9df;
  color: #354d65;
  font-size: 11px;
}

.achievement-plan-item {
  display: flex;
  width: 100%;
  min-width: 0;
  align-items: center;
  gap: 8px;
  padding: 9px 7px;
  border: 1px solid transparent;
  border-radius: 10px;
  color: #354d65;
  background: transparent;
  font: inherit;
  text-align: left;
  cursor: pointer;
  transition: all 0.3s ease;
}

.achievement-plan-item:hover,
.achievement-plan-item.selected {
  color: #354d65;
  background: #f6f1e6;
}

.plan-item-icon {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border-radius: 9px;
  color: #272b32;
  font-size: 11px;
}

.plan-item-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 3px;
}

.plan-item-copy strong,
.plan-item-copy small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.plan-item-copy strong {
  color: #272b32;
  font-size: 14px;
}

.plan-item-copy small {
  color: #272b32;
  font-size: 10px;
}

.achievement-material-list {
  display: grid;
  min-height: 0;
  align-content: start;
  gap: 8px;
  overflow: auto;
}

.achievement-material-item {
  display: flex;
  width: 100%;
  min-width: 0;
  align-items: center;
  gap: 10px;
  padding: 10px;
  border: 1px solid #eee9df;
  border-radius: 11px;
  color: #555d63;
  background: #fffdf8;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.achievement-material-item:hover,
.achievement-material-item.selected {
  color: #354d65;
  background: #f6f1e6;
}

.achievement-material-item.completed .status-icon {
  border-color: #bed1c2;
  color: #63806e;
  background: #e6eee8;
}

.achievement-material-item .material-copy {
  flex: 1;
}

.material-copy small {
  overflow: hidden;
  color: #929895;
  font-size: 9px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.achievement-detail {
  min-width: 0;
  min-height: 280px;
  padding: 22px;
  border: 1px solid #eee9df;
  border-radius: 14px;
  background: #faf8f2;
}

.achievement-detail-enter-active,
.achievement-detail-leave-active {
  transition: opacity 0.32s ease, transform 0.32s ease;
}

.achievement-detail-enter-from {
  transform: translateX(18px);
  opacity: 0;
}

.achievement-detail-leave-to {
  transform: translateX(-14px);
  opacity: 0;
}

.achievement-materials-enter-active,
.achievement-materials-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.achievement-materials-enter-from {
  transform: translateY(10px);
  opacity: 0;
}

.achievement-materials-leave-to {
  transform: translateY(-8px);
  opacity: 0;
}

.empty-plan-achievements {
  display: flex;
  min-height: 240px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  border: 1px solid #eee9df;
  border-radius: 14px;
  color: #737b83;
  background: #faf8f2;
  text-align: center;
}

.empty-plan-achievements > span {
  color: #b9955d;
  font-size: 23px;
}

.empty-plan-achievements h3 {
  margin: 9px 0 0;
  color: #354d65;
  font-size: 12px;
}

.empty-plan-achievements p {
  margin: 5px 0 0;
  font-size: 9px;
}

.detail-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  border-radius: 999px;
  color: #8c7650;
  background: #f5ecd8;
  font-size: 9px;
  font-weight: 700;
}

.detail-status.completed {
  color: #63806e;
  background: #e6eee8;
}

.achievement-detail h3 {
  margin: 17px 0 0;
  color: #354d65;
  font-size: 17px;
  line-height: 1.5;
  overflow-wrap: anywhere;
}

.detail-topic {
  margin: 7px 0 0;
  color: #737b83;
  font-size: 10px;
}

.detail-description {
  margin: 17px 0;
  color: #929895;
  font-size: 10px;
}

@media (prefers-reduced-motion: reduce) {
  .achievement-materials-enter-active,
  .achievement-materials-leave-active,
  .achievement-detail-enter-active,
  .achievement-detail-leave-active {
    transition: none;
  }

  .achievement-materials-enter-from,
  .achievement-materials-leave-to,
  .achievement-detail-enter-from,
  .achievement-detail-leave-to {
    transform: none;
  }
}

@media (max-width: 1000px) {
  .achievement-panel {
    flex: 0 0 auto;
  }

  .achievement-workspace {
    flex: none;
    grid-template-columns: minmax(0, 1fr);
    grid-template-rows: 200px 200px 350px;
    gap: 11px;
  }
}

.achievement-detail .open-material {
  width: fit-content;
  min-height: 38px;
}

.achievement-note {
  max-width: 1150px;
  margin: 10px auto 0;
  color: #929895;
  font-size: 9px;
  text-align: right;
}

.primary-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 10px;
  color: #fffdf8;
  background: #354d65;
  margin-top: 20px;
  font-size: 11px;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}
.primary-link:hover {
  background: #263b50;
}

@media (max-width: 760px) {
  .achievements-page {
    height: auto;
    min-height: 100%;
    overflow: visible;
  }

  .achievements-page.empty-state {
    padding: 18px 14px;
  }

  .achievements-page.empty-state .achievements-heading h1 {
    font-size: 21px;
  }
}

@media (max-width: 600px) {
  .achievements-page {
    padding: 20px 13px 28px;
  }
  .achievements-page.empty-state {
    padding: 18px 14px;
  }
  .achievements-heading h1 {
    font-size: 22px;
  }
  .heading-copy {
    max-width: 230px;
    font-size: 10px;
  }
  .progress-card {
    min-width: 108px;
    gap: 7px;
    padding: 8px;
  }
  .progress-medal {
    width: 30px;
    height: 30px;
  }
  .progress-card strong {
    font-size: 12px;
  }
  .achievement-panel {
    min-height: 300px;
    padding: 16px 12px;
  }
  .achievement-plan-list {
    max-height: 420px;
  }
  .achievement-material-list {
    max-height: 280px;
  }
  .achievement-detail {
    min-height: 220px;
    padding: 17px;
  }
  .material-item {
    flex-wrap: wrap;
    gap: 8px;
    padding: 10px;
  }
  .material-copy {
    flex-basis: calc(100% - 50px);
  }
  .status-badge {
    margin-left: 40px;
  }
  .open-material {
    margin-left: auto;
  }

  .achievement-workspace {
    gap: 11px;
  }
}
</style>
