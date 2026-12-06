<template>
  <main class="achievements-page">
    <header class="achievements-heading">
      <div>
        <p class="eyebrow">YOUR MILESTONES</p>
        <h1>成就系統</h1>
        <p class="heading-copy">每一次打開教材，都是向目標前進的一步。</p>
      </div>
      <div class="progress-card" aria-live="polite">
        <span class="progress-medal" aria-hidden="true">✦</span>
        <div>
          <strong>{{ completedCount }} / {{ materials.length }}</strong>
          <span>教材已完成</span>
        </div>
      </div>
    </header>

    <section class="achievement-panel" aria-label="教材成就進度">
      <div class="panel-heading">
        <div>
          <h2>教材探索紀錄</h2>
          <p>點開 AI 推薦的教材連結，就會解鎖對應成就。</p>
        </div>
        <span class="panel-icon" aria-hidden="true">🏅</span>
      </div>

      <div v-if="materials.length" class="material-list">
        <article
          v-for="material in materials"
          :key="material.id"
          class="material-item"
          :class="{ completed: material.completed }"
        >
          <span class="status-icon" aria-hidden="true">
            {{ material.completed ? "✓" : "○" }}
          </span>
          <div class="material-copy">
            <strong>{{ material.title }}</strong>
            <span v-if="material.topic">{{ material.topic }}</span>
            <span v-else>{{
              material.completed ? "已完成探索" : "等待開啟"
            }}</span>
          </div>
          <span class="status-badge" :class="{ done: material.completed }">
            {{ material.completed ? "已完成" : "未完成" }}
          </span>
          <a
            class="open-material"
            :href="material.href"
            target="_blank"
            rel="noopener noreferrer"
            :aria-label="`開啟教材：${material.title}`"
            @click="markMaterialComplete(material)"
          >
            開啟教材 <span aria-hidden="true">↗</span>
          </a>
        </article>
      </div>

      <div v-else class="empty-achievements">
        <span aria-hidden="true">✧</span>
        <h3>還沒有教材成就</h3>
        <p>先建立學習計畫取得 AI 推薦教材，再點開連結解鎖第一個成就。</p>
        <router-link to="/plan"
          >前往建立學習計畫 <span aria-hidden="true">→</span></router-link
        >
      </div>
    </section>

    <p class="achievement-note">已解鎖的成就會保存在這台裝置上。</p>
  </main>
</template>

<script>
import { computed } from "vue";
import { useStore } from "vuex";

function extractMaterials(markdown, topic) {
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
    const plan = computed(() => store.state.learningPlan);
    const achievements = computed(() => store.state.achievements);
    const materials = computed(() => {
      const completedById = new Map(
        achievements.value.map((item) => [item.id, item])
      );
      const currentMaterials = extractMaterials(
        plan.value?.result,
        plan.value?.topic
      ).map((material) => {
        const completed = completedById.get(material.id);
        return completed
          ? { ...material, ...completed, completed: true }
          : { ...material, completed: false };
      });
      const currentIds = new Set(currentMaterials.map((item) => item.id));
      const previousAchievements = achievements.value
        .filter((item) => !currentIds.has(item.id))
        .map((item) => ({ ...item, completed: true }));

      return [...currentMaterials, ...previousAchievements];
    });
    const completedCount = computed(
      () => materials.value.filter((item) => item.completed).length
    );

    const markMaterialComplete = (material) => {
      store.commit("completeMaterial", material);
    };

    return { materials, completedCount, markMaterialComplete };
  },
};
</script>

<style lang="scss" scoped>
.achievements-page {
  height: 100%;
  min-height: 0;
  overflow: auto;
  padding: 30px clamp(18px, 4vw, 54px) 36px;
  color: #272b32;
  background: #f6f1e6;
}

.achievements-heading {
  display: flex;
  max-width: 1150px;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin: 0 auto 20px;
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
  max-width: 1150px;
  min-height: 350px;
  margin: 0 auto;
  padding: 22px;
  border: 1px solid #e5dfd4;
  border-radius: 17px;
  background: #fffdf8;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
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
  color: #354d65;
  background: #e8edf1;
  font-size: 10px;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}

.open-material:hover {
  background: #dfe6ec;
}

.empty-achievements {
  display: flex;
  min-height: 260px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 26px;
  text-align: center;
}

.empty-achievements > span {
  display: grid;
  width: 48px;
  height: 48px;
  place-items: center;
  border-radius: 15px;
  color: #526a84;
  background: #e8edf1;
  font-size: 23px;
}

.empty-achievements h3 {
  margin: 12px 0 0;
  font-size: 14px;
}
.empty-achievements p {
  max-width: 370px;
  margin: 6px 0 13px;
  color: #737b83;
  font-size: 10px;
}
.empty-achievements a {
  color: #526a84;
  font-size: 10px;
  font-weight: 700;
  text-decoration: none;
}
.empty-achievements a:hover {
  text-decoration: underline;
}

.achievement-note {
  max-width: 1150px;
  margin: 10px auto 0;
  color: #929895;
  font-size: 9px;
  text-align: right;
}

@media (max-width: 600px) {
  .achievements-page {
    padding: 20px 13px 28px;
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
}
</style>
