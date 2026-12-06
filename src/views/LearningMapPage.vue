<template>
  <main class="learning-map-page">
    <header class="map-heading">
      <div>
        <p class="eyebrow">LEARNING PATH</p>
        <h1>學習地圖</h1>
        <p class="map-subtitle">
          {{
            plan
              ? `依照「${plan.topic}」的 AI 分析整理學習路徑`
              : "把學習目標拆解成清楚的階段"
          }}
        </p>
      </div>
      <router-link class="back-link" to="/plan"
        >返回分析結果 <span aria-hidden="true">↗</span></router-link
      >
    </header>

    <section v-if="!plan || !plan.result" class="empty-map-card">
      <span class="empty-map-icon" aria-hidden="true">⌁</span>
      <h2>先建立一份學習計畫</h2>
      <p>完成 AI 學習分析後，這裡會依據分析內容繪製你的專屬學習路徑。</p>
      <router-link class="primary-link" to="/plan"
        >前往建立學習計畫 <span aria-hidden="true">→</span></router-link
      >
    </section>

    <section v-else class="map-panel" aria-label="AI 學習路徑流程圖">
      <div class="map-toolbar">
        <div class="map-legend">
          <span class="legend-dot"></span> AI 規劃路徑
          <span class="legend-divider">·</span> {{ stages.length }} 個學習階段
        </div>
        <div class="map-hint">拖曳節點或畫布移動・使用滾輪縮放</div>
        <button class="fit-button" type="button" @click="fitMap">
          置中地圖
        </button>
      </div>

      <div class="flow-canvas">
        <VueFlow
          v-model:nodes="nodes"
          v-model:edges="edges"
          :fit-view-on-init="true"
          :nodes-connectable="false"
          :elements-selectable="false"
          :min-zoom="0.3"
          :max-zoom="1.5"
          :default-edge-options="{ type: 'smoothstep', animated: false }"
          aria-label="學習地圖，可拖曳探索各階段"
        >
          <template #node-topic="{ data }">
            <div class="map-node topic-node">
              <Handle type="source" :position="Position.Bottom" />
              <span class="node-kicker">LEARNING GOAL</span>
              <strong>{{ data.label }}</strong>
              <small>你的學習起點</small>
            </div>
          </template>
          <template #node-stage="{ data }">
            <div class="map-node stage-node">
              <Handle type="target" :position="Position.Top" />
              <Handle type="source" :position="Position.Bottom" />
              <span class="stage-number">{{ data.number }}</span>
              <div>
                <span class="node-kicker">LEARNING STAGE</span
                ><strong>{{ data.label }}</strong>
              </div>
              <small v-if="data.summary">{{ data.summary }}</small>
            </div>
          </template>
          <template #node-lesson="{ data }">
            <div class="map-node lesson-node">
              <Handle type="target" :position="Position.Top" />
              <span class="lesson-dot" aria-hidden="true">✓</span>
              <span>{{ data.label }}</span>
            </div>
          </template>
        </VueFlow>
      </div>
      <p class="map-footnote">地圖內容取自 AI 分析結果；可拖曳節點調整版面。</p>
    </section>
  </main>
</template>

<script>
import { computed, nextTick, ref, watch } from "vue";
import { Handle, Position, VueFlow, useVueFlow } from "@vue-flow/core";
import { useStore } from "vuex";

import "@vue-flow/core/dist/style.css";
import "@vue-flow/core/dist/theme-default.css";

const stageHeading =
  /(?:第\s*[\d一二三四五六七八九十]+\s*(?:階段|週|章|單元|模組)|(?:階段|phase|week|module|chapter)\s*\d+|階段|週次|模組|章節|單元)/i;
const excludedHeading =
  /(?:教材|資源|推薦|總結|結語|學習目標|前置知識|注意事項|預估時程|參考資料)/i;

function parseStages(markdown) {
  const sections = [];
  let section = null;
  const listItems = [];

  String(markdown || "")
    .split(/\r?\n/)
    .forEach((line) => {
      const heading = line.match(/^#{1,4}\s+(.+)$/);
      if (heading) {
        section = { title: heading[1].replace(/\*\*/g, "").trim(), items: [] };
        sections.push(section);
        return;
      }

      const listItem = line.match(/^\s*(?:[-*+]\s+|\d+[.)]\s+)(.+)$/);
      if (listItem) {
        const item = listItem[1].replace(/\*\*/g, "").trim();
        if (section) section.items.push(item);
        listItems.push(item);
        return;
      }

      if (section && line.trim() && !line.includes("|")) {
        const text = line.replace(/\*\*/g, "").trim();
        if (!/^[-*_`>]/.test(text)) section.items.push(text);
      }
    });

  let chosen = sections.filter((item) => stageHeading.test(item.title));
  if (!chosen.length) {
    chosen = sections.filter((item) => !excludedHeading.test(item.title));
  }

  if (chosen.length) {
    return chosen.map((item) => ({
      title: item.title
        .replace(/^第\s*([\d一二三四五六七八九十]+)\s*/, "")
        .replace(/^[：:、.\s]+/, ""),
      items: item.items.slice(0, 6),
    }));
  }

  const uniqueItems = [...new Set(listItems)];
  if (uniqueItems.length) {
    return uniqueItems.slice(0, 8).map((item, index) => ({
      title: `學習重點 ${index + 1}`,
      items: [item],
    }));
  }

  const paragraphs = String(markdown || "")
    .split(/\r?\n/)
    .map((line) => line.replace(/^#{1,4}\s+/, "").trim())
    .filter((line) => line && !/^[-*_`>|]/.test(line) && !line.includes("|"));
  return paragraphs.slice(0, 5).map((item, index) => ({
    title: `學習階段 ${index + 1}`,
    items: [item.replace(/\*\*/g, "")],
  }));
}

export default {
  name: "LearningMapPage",
  components: { VueFlow, Handle },
  setup() {
    const store = useStore();
    const { fitView } = useVueFlow();
    const plan = computed(() => store.state.learningPlan);
    const stages = computed(() => parseStages(plan.value?.result));
    const nodes = ref([]);
    const edges = ref([]);

    const buildMap = async () => {
      if (!plan.value?.result) {
        nodes.value = [];
        edges.value = [];
        return;
      }

      const gap = 275;
      const firstX = 45;
      const stageY = 205;
      const lessonGap = 88;
      const centerX = firstX + (Math.max(stages.value.length - 1, 0) * gap) / 2;
      const nextNodes = [
        {
          id: "learning-goal",
          type: "topic",
          position: { x: centerX + 6, y: 24 },
          data: { label: plan.value.topic || "我的學習目標" },
        },
      ];
      const nextEdges = [];

      stages.value.forEach((stage, index) => {
        const stageId = `stage-${index + 1}`;
        const x = firstX + index * gap;
        nextNodes.push({
          id: stageId,
          type: "stage",
          position: { x, y: stageY },
          data: {
            number: String(index + 1).padStart(2, "0"),
            label: stage.title,
            summary: stage.items.length
              ? `${stage.items.length} 個學習重點`
              : "AI 建議階段",
          },
        });
        nextEdges.push({
          id: `goal-${stageId}`,
          source: "learning-goal",
          target: stageId,
        });

        stage.items.forEach((item, lessonIndex) => {
          const lessonId = `${stageId}-lesson-${lessonIndex + 1}`;
          nextNodes.push({
            id: lessonId,
            type: "lesson",
            position: { x: x + 7, y: stageY + 125 + lessonIndex * lessonGap },
            data: { label: item },
          });
          nextEdges.push({
            id: `${stageId}-${lessonId}`,
            source: stageId,
            target: lessonId,
          });
        });
      });

      nodes.value = nextNodes;
      edges.value = nextEdges;
      await nextTick();
      fitView({ padding: 0.18, duration: 250 });
    };

    watch(() => plan.value?.result, buildMap, { immediate: true });

    const fitMap = () => fitView({ padding: 0.18, duration: 250 });

    return { plan, stages, nodes, edges, Position, fitMap };
  },
};
</script>

<style lang="scss" scoped>
.learning-map-page {
  display: flex;
  height: 100%;
  min-height: 0;
  flex-direction: column;
  padding: 24px 28px 20px;
  color: #272b32;
  background: #f6f1e6;
}

.map-heading {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 15px;
}

.eyebrow {
  margin: 0 0 3px;
  color: #b9955d;
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.16em;
}

.map-heading h1 {
  margin: 0;
  font-size: 24px;
  line-height: 1.35;
}

.map-subtitle {
  margin: 4px 0 0;
  color: #737b83;
  font-size: 11px;
}

.back-link,
.primary-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 10px;
  color: #354d65;
  background: #e8edf1;
  font-size: 11px;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}

.back-link:hover {
  background: #dfe6ec;
}

.map-panel {
  display: flex;
  flex: 1 1 auto;
  min-height: 0;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid #e5dfd4;
  border-radius: 17px;
  background: #fffdf8;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
}

.map-toolbar {
  display: flex;
  min-height: 53px;
  flex: 0 0 auto;
  align-items: center;
  gap: 12px;
  padding: 8px 17px;
  border-bottom: 1px solid #eee9df;
}

.map-legend {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #354d65;
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #b9955d;
}

.legend-divider {
  color: #a5aaa8;
}
.map-hint {
  margin-left: auto;
  color: #929895;
  font-size: 10px;
}

.fit-button {
  min-height: 30px;
  padding: 0 10px;
  border: 1px solid #e5dfd4;
  border-radius: 8px;
  color: #526a84;
  background: #fffdf8;
  font: inherit;
  font-size: 10px;
  cursor: pointer;
}

.fit-button:hover {
  background: #f1eee5;
}

.flow-canvas {
  flex: 1 1 auto;
  min-height: 280px;
}

.flow-canvas :deep(.vue-flow) {
  background: #fffdf8;
}

.flow-canvas :deep(.vue-flow__background pattern circle) {
  fill: #d8d4ca;
}

.flow-canvas :deep(.vue-flow__edge-path) {
  stroke: #aab8c2;
  stroke-width: 2;
}

.flow-canvas :deep(.vue-flow__handle) {
  width: 8px;
  height: 8px;
  border: 2px solid #fffdf8;
  background: #8295a5;
}

.map-node {
  position: relative;
  display: flex;
  width: 220px;
  align-items: flex-start;
  border: 1px solid #e5dfd4;
  border-radius: 13px;
  background: #fffdf8;
  box-shadow: 0 8px 20px rgba(47, 50, 53, 0.08);
  text-align: left;
}

.topic-node {
  width: 208px;
  flex-direction: column;
  padding: 14px 17px;
  border-color: #354d65;
  color: #fffdf8;
  background: #354d65;
}

.topic-node .node-kicker {
  color: #d9c59f;
}
.topic-node strong {
  font-size: 15px;
}
.topic-node small {
  margin-top: 3px;
  color: #d2dbe0;
  font-size: 10px;
}

.node-kicker {
  display: block;
  margin-bottom: 3px;
  color: #a58a5a;
  font-size: 8px;
  font-weight: 750;
  letter-spacing: 0.12em;
}

.stage-node {
  min-height: 74px;
  align-items: center;
  gap: 11px;
  padding: 12px 14px;
  border-color: #d8e0e5;
  background: #edf1f3;
}

.stage-number {
  display: grid;
  width: 31px;
  height: 31px;
  flex: 0 0 31px;
  place-items: center;
  border-radius: 10px;
  color: #fffdf8;
  background: #526a84;
  font-size: 10px;
  font-weight: 750;
}

.stage-node strong {
  display: block;
  color: #354d65;
  font-size: 12px;
  line-height: 1.45;
}
.stage-node small {
  position: absolute;
  right: 14px;
  bottom: 7px;
  color: #838d93;
  font-size: 8px;
}

.lesson-node {
  min-height: 50px;
  align-items: center;
  gap: 9px;
  padding: 10px 12px;
  color: #555d63;
  font-size: 10px;
  line-height: 1.5;
  overflow-wrap: anywhere;
}

.lesson-dot {
  display: grid;
  width: 20px;
  height: 20px;
  flex: 0 0 20px;
  place-items: center;
  border-radius: 7px;
  color: #63806e;
  background: #e6eee8;
  font-size: 10px;
  font-weight: 750;
}

.map-footnote {
  flex: 0 0 auto;
  margin: 0;
  padding: 8px 15px;
  border-top: 1px solid #eee9df;
  color: #929895;
  font-size: 9px;
}

.empty-map-card {
  display: flex;
  flex: 1;
  min-height: 300px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px;
  border: 1px solid #e5dfd4;
  border-radius: 17px;
  background: #fffdf8;
  text-align: center;
}

.empty-map-icon {
  display: grid;
  width: 54px;
  height: 54px;
  place-items: center;
  border-radius: 17px;
  color: #526a84;
  background: #e8edf1;
  font-size: 25px;
}

.empty-map-card h2 {
  margin: 15px 0 0;
  font-size: 17px;
}
.empty-map-card p {
  max-width: 380px;
  margin: 7px 0 17px;
  color: #737b83;
  font-size: 11px;
}
.primary-link {
  color: #fffdf8;
  background: #354d65;
}
.primary-link:hover {
  background: #263b50;
}

@media (max-width: 760px) {
  .learning-map-page {
    height: 100%;
    min-height: 100%;
    padding: 18px 14px;
  }
  .map-heading h1 {
    font-size: 21px;
  }
  .map-toolbar {
    flex-wrap: wrap;
    gap: 6px 10px;
    padding: 8px 11px;
  }
  .map-hint {
    order: 3;
    width: 100%;
    margin-left: 0;
    font-size: 9px;
  }
  .fit-button {
    margin-left: auto;
  }
  .flow-canvas {
    min-height: 260px;
  }
}
</style>
