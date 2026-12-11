<template>
  <main class="learning-map-page">
    <section
      v-if="!learningPlans.length"
      data-guide="learning-map-content"
      class="empty-map-card"
    >
      <i class="fa-regular fa-map"></i>
      <h2>先建立一份學習計畫</h2>
    </section>

    <section v-else class="map-workspace">
      <aside
        class="map-plan-index"
        aria-label="目前建立的學習計劃"
        :data-guide="plan && plan.result ? undefined : 'learning-map-content'"
      >
        <h2>我的學習計劃</h2>
        <button
          v-for="item in learningPlans"
          :key="planKey(item)"
          class="map-plan-item"
          :class="{ selected: isSelectedPlan(item) }"
          type="button"
          @click="selectPlan(item)"
        >
          <span class="map-plan-icon" aria-hidden="true">
            <i class="fa-solid fa-map"></i>
          </span>
          <span class="map-plan-copy">
            <strong>{{ item.topic || "未命名計劃" }}</strong>
            <small>{{
              formatPlanDate(item.updatedAt || item.created_at)
            }}</small>
          </span>
        </button>
      </aside>

      <Transition name="map-plan" mode="out-in">
        <section
          v-if="plan && plan.result"
          :key="planKey(plan)"
          class="map-panel"
          aria-label="AI 學習路徑流程圖"
        >
          <div class="map-toolbar">
            <div class="map-hint">
              {{ plan.topic || "學習路線" }} · 拖曳畫布移動・捏合或滾輪縮放
            </div>
            <div
              class="map-zoom-controls"
              role="group"
              aria-label="地圖縮放控制"
            >
              <button
                class="zoom-button"
                type="button"
                aria-label="縮小地圖"
                title="縮小地圖"
                @click="zoomMapOut"
              >
                <i class="fa-solid fa-minus" aria-hidden="true"></i>
              </button>
              <button
                class="zoom-button"
                type="button"
                aria-label="放大地圖"
                title="放大地圖"
                @click="zoomMapIn"
              >
                <i class="fa-solid fa-plus" aria-hidden="true"></i>
              </button>
            </div>
            <button class="fit-button" type="button" @click="fitMap">
              置中地圖
            </button>
          </div>

          <div class="flow-canvas" data-guide="learning-map-content">
            <VueFlow
              v-model:nodes="nodes"
              v-model:edges="edges"
              :fit-view-on-init="true"
              :nodes-draggable="false"
              :nodes-connectable="false"
              :elements-selectable="false"
              :min-zoom="0.1"
              :max-zoom="1.5"
              :default-edge-options="{ type: 'smoothstep', animated: false }"
              aria-label="學習地圖，可拖曳畫布移動"
            >
              <template #node-topic="{ data }">
                <div class="map-node topic-node">
                  <Handle type="source" :position="Position.Right" />
                  <strong>{{ data.label }}</strong>
                </div>
              </template>
              <template #node-stage="{ data }">
                <div class="map-node stage-node">
                  <Handle type="target" :position="Position.Left" />
                  <Handle type="source" :position="Position.Right" />
                  <span class="stage-number">{{ data.number }}</span>
                  <div class="stage-copy">
                    <strong>{{ data.label }}</strong>
                    <small>{{ data.duration || data.summary }}</small>
                  </div>
                </div>
              </template>
              <template #node-lesson="{ data }">
                <div class="map-node lesson-node">
                  <Handle type="target" :position="Position.Left" />
                  <span class="lesson-dot" aria-hidden="true">✓</span>
                  <span>{{ data.label }}</span>
                </div>
              </template>
            </VueFlow>
          </div>
        </section>
      </Transition>
    </section>
  </main>
</template>

<script>
import { computed, nextTick, ref, watch } from "vue";
import { Handle, Position, VueFlow, useVueFlow } from "@vue-flow/core";
import { useRoute } from "vue-router";
import { useStore } from "vuex";

import "@vue-flow/core/dist/style.css";
import "@vue-flow/core/dist/theme-default.css";

const stageHeading =
  /(?:第\s*[\d一二三四五六七八九十]+\s*(?:階段|週|章|單元|模組)|(?:階段|phase|stage|week|module|chapter|milestone)\s*\d+)/i;
const excludedHeading =
  /(?:教材|資源|推薦|總結|結語|學習目標|前置知識|注意事項|預估時程|參考資料|驗證標準|驗收標準|檢核標準|評量標準)/i;
const stageTitlePrefix =
  /^(?:第\s*[\d一二三四五六七八九十]+\s*階段|階段\s*[\d一二三四五六七八九十]+|(?:phase|stage)\s*#?\s*\d+)\s*[：:、.．—-]?\s*/i;
const nonLearningContent =
  /^(?:驗證標準|驗收標準|檢核標準|檢查標準|評量標準|測試標準|完成標準|驗證方式|validation criteria|verification criteria|acceptance criteria|success criteria)(?:\s*[:：—-]\s*.*)?$/i;

function extractDuration(value) {
  const text = String(value || "");
  const rangePattern =
    /(\d+(?:\.\d+)?)\s*(?:~|～|至|到|-|–)\s*(\d+(?:\.\d+)?)\s*(小時|小时|時|hours?|hrs?|分鐘|分|週|周|星期|天|日)/gi;
  const ranges = [];
  let range = rangePattern.exec(text);

  while (range) {
    ranges.push(range);
    range = rangePattern.exec(text);
  }

  const preferredRange =
    ranges.find((item) => /小時|小时|時|hours?|hrs?/i.test(item[3])) ||
    ranges[0];
  if (preferredRange) {
    return `${preferredRange[1]}~${preferredRange[2]} ${preferredRange[3]}`;
  }

  const singlePattern =
    /(\d+(?:\.\d+)?)\s*(小時|小时|時|hours?|hrs?|分鐘|分|週|周|星期|天|日)/gi;
  const durations = [];
  let duration = singlePattern.exec(text);

  while (duration) {
    durations.push(duration);
    duration = singlePattern.exec(text);
  }

  const preferredDuration =
    durations.find((item) => /小時|小时|時|hours?|hrs?/i.test(item[2])) ||
    durations[0];
  return preferredDuration
    ? `${preferredDuration[1]} ${preferredDuration[2]}`
    : "";
}

function stripBracketedText(value) {
  const bracketPatterns = [
    /\([^()]*\)/g,
    /（[^（）]*）/g,
    /\[[^\]]*\]/g,
    /［[^［］]*］/g,
    /【[^【】]*】/g,
  ];
  let text = String(value || "");
  let previousText = "";

  while (text !== previousText) {
    previousText = text;
    bracketPatterns.forEach((pattern) => {
      text = text.replace(pattern, "");
    });
  }

  return text;
}

function cleanStageTitle(value) {
  return stripBracketedText(value)
    .replace(/^[\s/|>#+*_]+/, "")
    .replace(stageTitlePrefix, "")
    .replace(/^(?:week|milestone)\s*#?\s*\d*\s*[：:、.．—-]?\s*/i, "")
    .replace(
      /[（(]\s*(?:week\s*\d+|第\s*[\d一二三四五六七八九十]+\s*週)\s*[）)]/gi,
      ""
    )
    .replace(
      /\s*[—–-]?\s*(?:(?:預計|預估|約需)\s*)?(?:耗時|所需時間|學習時間|時間|時長|estimated(?:\s+time|\s+duration)?)\s*[:：]?\s*.*$/i,
      ""
    )
    .replace(
      /[（(][^()（）]*(?:小時|小时|時|hours?|hrs?|分鐘|分|週|周|星期|天|日)[^()（）]*[）)]/gi,
      ""
    )
    .replace(
      /\s*[—–-]?\s*\d+(?:\.\d+)?\s*(?:(?:~|～|至|到|-|–)\s*\d+(?:\.\d+)?\s*)?(?:小時|小时|時|hours?|hrs?|分鐘|分|週|周|星期|天|日)\s*$/gi,
      ""
    )
    .replace(/[（(]\s*[）)]/g, "")
    .replace(/[：:、—–-]+\s*$/g, "")
    .replace(/\b(?:week|milestone)\s*#?\s*\d*\b/gi, "")
    .replace(/[（(]\s*[）)]/g, "")
    .replace(/\s{2,}/g, " ")
    .replace(/^[：:、,，.．—–-]+\s*/, "")
    .trim();
}

function cleanNodeText(value) {
  const text = stripBracketedText(value)
    .replace(/^[\s/|>#+*_]+/, "")
    .replace(stageTitlePrefix, "")
    .replace(/\b(?:week|milestone)\s*#?\s*\d*\b/gi, "")
    .replace(/[（(]\s*[）)]/g, "")
    .replace(/\s+([：:、,，.．!?！？])/g, "$1")
    .replace(/[：:、—–-]+\s*$/g, "")
    .replace(/\s{2,}/g, " ")
    .replace(/^[：:、,，.．—–-]+\s*/, "")
    .trim();

  return nonLearningContent.test(text) ? "" : text;
}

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

  let chosen = sections.filter(
    (item) => stageHeading.test(item.title) || extractDuration(item.title)
  );
  if (!chosen.length) {
    chosen = sections.filter((item) => !excludedHeading.test(item.title));
  }

  if (chosen.length) {
    return chosen.map((item) => ({
      title: cleanStageTitle(item.title) || "學習內容",
      duration: extractDuration(item.title),
      items: item.items.map(cleanNodeText).filter(Boolean).slice(0, 6),
    }));
  }

  const uniqueItems = [
    ...new Set(listItems.map(cleanNodeText).filter(Boolean)),
  ];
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
  return paragraphs
    .map((item) => cleanNodeText(item.replace(/\*\*/g, "")))
    .filter(Boolean)
    .slice(0, 5)
    .map((item, index) => ({
      title: `學習階段 ${index + 1}`,
      items: [item],
    }));
}

export default {
  name: "LearningMapPage",
  components: { VueFlow, Handle },
  setup() {
    const store = useStore();
    const route = useRoute();
    const { fitView, zoomIn, zoomOut } = useVueFlow();
    const learningPlans = computed(() => store.state.learningPlans);
    const planKey = (item) =>
      String(
        item._id ||
          item.id ||
          `${item.topic || "plan"}-${item.updatedAt || item.created_at || ""}`
      );
    const selectedPlanId = ref(
      String(
        route.query.planId ||
          (store.state.learningPlan && planKey(store.state.learningPlan)) ||
          (learningPlans.value[0] && planKey(learningPlans.value[0])) ||
          ""
      )
    );
    const plan = computed(
      () =>
        learningPlans.value.find(
          (item) => planKey(item) === selectedPlanId.value
        ) ||
        learningPlans.value[0] ||
        store.state.learningPlan
    );
    const isSelectedPlan = (item) =>
      plan.value && planKey(item) === planKey(plan.value);
    const selectPlan = (item) => {
      selectedPlanId.value = planKey(item);
    };
    const formatPlanDate = (value) => {
      if (!value) return "日期未提供";
      const date = new Date(value);
      return Number.isNaN(date.getTime())
        ? "日期未提供"
        : date.toLocaleDateString("zh-TW");
    };
    const stages = computed(() => parseStages(plan.value?.result));
    const nodes = ref([]);
    const edges = ref([]);

    const buildMap = async () => {
      if (!plan.value?.result) {
        nodes.value = [];
        edges.value = [];
        return;
      }

      const branchGap = 110;
      const stageY =
        70 +
        ((Math.max(...stages.value.map((stage) => stage.items.length), 1) - 1) *
          branchGap) /
          2;
      let nextStageX = 315;
      const stageLayouts = stages.value.map((stage) => {
        const layout = {
          x: nextStageX,
          lessonX: stage.items.length ? nextStageX + 270 : null,
        };
        nextStageX += stage.items.length ? 570 : 300;
        return layout;
      });
      const nextNodes = [
        {
          id: "learning-goal",
          type: "topic",
          position: { x: 35, y: stageY },
          data: { label: plan.value.topic || "我的學習目標" },
        },
      ];
      const nextEdges = [];

      stages.value.forEach((stage, index) => {
        const stageId = `stage-${index + 1}`;
        const layout = stageLayouts[index];
        nextNodes.push({
          id: stageId,
          type: "stage",
          position: { x: layout.x, y: stageY },
          data: {
            number: String(index + 1).padStart(2, "0"),
            label: stage.title,
            duration: stage.duration,
            summary: stage.items.length
              ? `${stage.items.length} 個學習重點`
              : "AI 建議階段",
          },
        });
        const previousStage = stages.value[index - 1];
        if (index === 0) {
          nextEdges.push({
            id: `goal-${stageId}`,
            source: "learning-goal",
            target: stageId,
          });
        } else if (!previousStage.items.length) {
          nextEdges.push({
            id: `stage-${index}-stage-${index + 1}`,
            source: `stage-${index}`,
            target: stageId,
          });
        }

        stage.items.forEach((item, lessonIndex) => {
          const lessonId = `${stageId}-lesson-${lessonIndex + 1}`;
          const lessonY =
            stageY + (lessonIndex - (stage.items.length - 1) / 2) * branchGap;
          nextNodes.push({
            id: lessonId,
            type: "lesson",
            position: { x: layout.lessonX, y: lessonY },
            data: { label: item },
          });
          nextEdges.push({
            id: `${stageId}-${lessonId}`,
            source: stageId,
            target: lessonId,
          });

          if (index < stages.value.length - 1) {
            nextEdges.push({
              id: `${lessonId}-stage-${index + 2}`,
              source: lessonId,
              target: `stage-${index + 2}`,
            });
          }
        });
      });

      nodes.value = nextNodes;
      edges.value = nextEdges;
      await nextTick();
      fitView({ padding: 0.18, duration: 250 });
    };

    watch(plan, buildMap, { immediate: true });

    const fitMap = () => fitView({ padding: 0.18, duration: 250 });
    const zoomMapIn = () => zoomIn({ duration: 180 });
    const zoomMapOut = () => zoomOut({ duration: 180 });

    return {
      learningPlans,
      plan,
      stages,
      nodes,
      edges,
      Position,
      fitMap,
      zoomMapIn,
      zoomMapOut,
      planKey,
      isSelectedPlan,
      selectPlan,
      formatPlanDate,
    };
  },
};
</script>

<style lang="scss" scoped>
.learning-map-page {
  display: flex;
  height: 100%;
  min-height: 0;
  flex-direction: column;
  padding: 20px;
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

.map-plan-enter-active,
.map-plan-leave-active {
  transition: opacity 0.32s ease, transform 0.32s ease;
}

.map-plan-enter-from {
  transform: translateX(18px);
  opacity: 0;
}

.map-plan-leave-to {
  transform: translateX(-14px);
  opacity: 0;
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

.map-zoom-controls {
  display: inline-flex;
  flex: 0 0 auto;
  gap: 5px;
}

.zoom-button {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border: 1px solid #e5dfd4;
  border-radius: 8px;
  color: #526a84;
  background: #fffdf8;
  font: inherit;
  cursor: pointer;
}

.zoom-button:hover {
  background: #f1eee5;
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
  display: block;
  margin-top: 2px;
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
  font-size: 16px;
}
.empty-map-card p {
  max-width: 380px;
  margin: 7px 0 17px;
  color: #737b83;
  font-size: 11px;
}
.empty-map-card i {
  font-size: 36px;
}

.primary-link {
  color: #fffdf8;
  background: #354d65;
  margin-top: 30px;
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
    width: 100px;
  }
  .flow-canvas {
    min-height: 260px;
  }
}

.map-workspace {
  display: grid;
  min-height: 0;
  flex: 1;
  grid-template-columns: minmax(210px, 0.28fr) minmax(0, 1fr);
  gap: 14px;
}

.map-plan-index {
  min-width: 0;
  overflow: auto;
  padding: 14px 11px;
  border: 1px solid #e5dfd4;
  border-radius: 15px;
  background: #fffdf8;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
}

.map-plan-index h2 {
  margin: 0 5px 11px;
  padding-bottom: 11px;
  border-bottom: 1px solid #eee9df;
  color: #354d65;
  font-size: 12px;
}

.map-plan-item {
  display: flex;
  width: 100%;
  min-width: 0;
  align-items: center;
  gap: 9px;
  margin-top: 7px;
  padding: 9px 7px;
  border: 1px solid transparent;
  border-radius: 10px;
  color: #555d63;
  background: transparent;
  font: inherit;
  text-align: left;
  cursor: pointer;
  transition: all 0.3s ease;
}

.map-plan-item:hover,
.map-plan-item.selected {
  color: #354d65;
  background: #f6f1e6;
}

.map-plan-icon {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border-radius: 9px;
  color: #272b32;
  font-size: 11px;
}

.map-plan-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 2px;
}

.map-plan-copy strong,
.map-plan-copy small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.map-plan-copy strong {
  color: #272b32;
  font-size: 14px;
}

.map-plan-copy small {
  color: #272b32;
  font-size: 10px;
}

.map-toolbar .map-hint {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (prefers-reduced-motion: reduce) {
  .map-plan-enter-active,
  .map-plan-leave-active {
    transition: none;
  }

  .map-plan-enter-from,
  .map-plan-leave-to {
    transform: none;
  }
}

@media (max-width: 760px) {
  .map-workspace {
    grid-template-columns: minmax(0, 1fr);
    grid-template-rows: auto minmax(100px, 1fr);
    gap: 10px;
    overflow: visible;
  }

  .map-plan-index {
    max-height: 370px;
    padding: 10px 8px;
  }

  .map-plan-index h2 {
    margin-bottom: 6px;
    padding-bottom: 7px;
  }

  .map-panel {
    min-height: 350px;
  }
}
</style>
