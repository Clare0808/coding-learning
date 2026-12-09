<template>
  <main class="page plan-page">
    <button
      data-guide="plan-content"
      class="plan-floating-action"
      type="button"
      :aria-label="isCreating ? '返回學習計劃' : '建立學習計劃'"
      :title="isCreating ? '返回學習計劃' : '建立學習計劃'"
      :disabled="isCreating && isSubmitting"
      @click="isCreating ? cancelNewPlan() : startNewPlan()"
    >
      <i
        class="fa-solid"
        :class="isCreating ? 'fa-arrow-left' : 'fa-plus'"
        aria-hidden="true"
      ></i>
    </button>

    <Transition name="plan-mode" mode="out-in">
      <section v-if="!isCreating" key="plan-list" class="plans-workspace">
        <aside class="plans-index" aria-label="目前建立的學習計劃">
          <div class="plans-index-heading">
            <h2>我的計劃</h2>
          </div>
          <button
            v-for="plan in learningPlans"
            :key="planKey(plan)"
            class="plan-index-item"
            :class="{ selected: isSelectedPlan(plan) }"
            type="button"
            @click="selectPlan(plan)"
          >
            <span class="plan-index-icon" aria-hidden="true">
              <i class="fa-solid fa-book-open"></i>
            </span>
            <span class="plan-index-copy">
              <strong>{{ plan.topic || "未命名計劃" }}</strong>
              <small>{{
                formatPlanDate(plan.updatedAt || plan.created_at)
              }}</small>
            </span>
          </button>
        </aside>

        <section class="plan-detail-panel" aria-live="polite">
          <Transition name="plan-detail" mode="out-in">
            <div
              :key="selectedPlan ? planKey(selectedPlan) : 'empty-plan'"
              class="plan-detail-content"
            >
              <template v-if="selectedPlan">
                <header class="selected-plan-heading">
                  <div>
                    <h2>{{ selectedPlan.topic || "學習計劃" }}</h2>
                    <small>{{
                      formatPlanDate(
                        selectedPlan.updatedAt || selectedPlan.created_at
                      )
                    }}</small>
                  </div>
                  <div class="plan-detail-actions">
                    <router-link
                      class="map-link-button"
                      :to="{
                        name: 'LearningMapPage',
                        query: {
                          planId:
                            selectedPlan._id || selectedPlan.id || undefined,
                        },
                      }"
                    >
                      查看學習地圖
                    </router-link>
                    <button
                      class="delete-plan-button"
                      type="button"
                      :disabled="isDeletingPlan"
                      @click="requestDeletePlan(selectedPlan)"
                    >
                      {{ isDeletingPlan ? "刪除中" : "刪除計劃" }}
                    </button>
                  </div>
                </header>
                <p v-if="deleteError" class="delete-plan-error" role="alert">
                  {{ deleteError }}
                </p>
                <div
                  class="selected-plan-result"
                  @click="
                    handleMaterialClick(
                      $event,
                      selectedPlan.topic,
                      selectedPlan._id || selectedPlan.id
                    )
                  "
                >
                  <div
                    class="response-markdown"
                    v-html="selectedPlanHtml"
                  ></div>
                </div>
              </template>
              <div v-else class="empty-plan-detail">
                <i class="fa-solid fa-bars-staggered"></i>
                <h2>先建立一份學習計畫</h2>
              </div>
            </div>
          </Transition>
        </section>
      </section>

      <section
        v-else
        key="plan-create"
        class="planner-layout"
        aria-label="建立個人學習計畫"
      >
        <section
          class="question-card"
          aria-live="polite"
          :aria-busy="isSubmitting"
        >
          <div class="progress-track" aria-label="問卷進度">
            <span :style="{ width: `${(currentStep / 5) * 100}%` }"></span>
          </div>

          <Transition name="question-step" mode="out-in">
            <div :key="currentStep" class="question-content">
              <template v-if="currentStep === 1">
                <h2>{{ currentQuestion.title }}</h2>
                <p class="question-hint">{{ currentQuestion.hint }}</p>
                <div
                  class="topic-input-wrap"
                  :class="{ selected: answers.topicType === 'custom' }"
                >
                  <input
                    v-model.trim="answers.customTopic"
                    type="text"
                    :placeholder="currentQuestion.inputPlaceholder"
                    :aria-label="currentQuestion.inputLabel"
                    @focus="answers.topicType = 'custom'"
                  />
                </div>
                <div class="options-grid topic-options">
                  <button
                    v-for="topic in topics"
                    :key="topic.value"
                    class="option-card topic-card"
                    :class="{ chosen: answers.topicType === topic.value }"
                    type="button"
                    :aria-pressed="answers.topicType === topic.value"
                    @click="selectTopic(topic.value)"
                  >
                    <span class="option-copy"
                      ><strong>{{ topic.label }}</strong
                      ><small>{{ topic.description }}</small></span
                    >
                    <span class="check-mark" aria-hidden="true">✓</span>
                  </button>
                </div>
              </template>

              <template v-else-if="currentStep === 2">
                <h2>{{ currentQuestion.title }}</h2>
                <p class="question-hint">{{ currentQuestion.hint }}</p>
                <div class="options-list">
                  <button
                    v-for="level in experienceLevels"
                    :key="level.value"
                    class="option-card list-card"
                    :class="{ chosen: answers.experience === level.value }"
                    type="button"
                    :aria-pressed="answers.experience === level.value"
                    @click="answers.experience = level.value"
                  >
                    <span class="option-copy"
                      ><strong>{{ level.label }}</strong
                      ><small>{{ level.description }}</small></span
                    >
                    <span class="radio-mark" aria-hidden="true"
                      ><span></span
                    ></span>
                  </button>
                </div>
              </template>

              <template v-else-if="currentStep === 3">
                <h2>{{ currentQuestion.title }}</h2>
                <p class="question-hint">{{ currentQuestion.hint }}</p>
                <div class="options-grid goal-options">
                  <button
                    v-for="goal in goals"
                    :key="goal.value"
                    class="option-card goal-card"
                    :class="{ chosen: answers.goals.includes(goal.value) }"
                    type="button"
                    :aria-pressed="answers.goals.includes(goal.value)"
                    @click="toggleSelection('goals', goal.value)"
                  >
                    <span class="option-copy"
                      ><strong>{{ goal.label }}</strong
                      ><small>{{ goal.description }}</small></span
                    >
                    <span class="check-mark" aria-hidden="true">✓</span>
                  </button>
                </div>
                <label class="optional-input">
                  <div
                    class="topic-input-wrap"
                    :class="{ selected: Boolean(answers.customGoal) }"
                  >
                    <input
                      v-model.trim="answers.customGoal"
                      type="text"
                      :placeholder="currentQuestion.customPlaceholder"
                    />
                  </div>
                </label>
              </template>

              <template v-else-if="currentStep === 4">
                <h2>{{ currentQuestion.title }}</h2>
                <p class="question-hint">{{ currentQuestion.hint }}</p>
                <div class="options-grid method-options">
                  <button
                    v-for="method in methods"
                    :key="method.value"
                    class="option-card method-card"
                    :class="{ chosen: answers.methods.includes(method.value) }"
                    type="button"
                    :aria-pressed="answers.methods.includes(method.value)"
                    @click="toggleSelection('methods', method.value)"
                  >
                    <span class="option-copy"
                      ><strong>{{ method.label }}</strong
                      ><small>{{ method.description }}</small></span
                    >
                    <span class="check-mark" aria-hidden="true">✓</span>
                  </button>
                </div>
              </template>

              <template v-else>
                <h2>{{ currentQuestion.title }}</h2>
                <p class="question-hint">{{ currentQuestion.hint }}</p>
                <div class="options-list hours-options">
                  <button
                    v-for="time in weeklyHours"
                    :key="time.value"
                    class="option-card list-card time-card"
                    :class="{ chosen: answers.hours === time.value }"
                    type="button"
                    :aria-pressed="answers.hours === time.value"
                    @click="answers.hours = time.value"
                  >
                    <span class="option-copy"
                      ><strong>{{ time.label }}</strong
                      ><small>{{ time.description }}</small></span
                    >
                    <span class="radio-mark" aria-hidden="true"
                      ><span></span
                    ></span>
                  </button>
                </div>
              </template>
            </div>
          </Transition>

          <div class="card-footer">
            <button
              class="back-button"
              type="button"
              :disabled="currentStep === 1"
              @click="previousStep"
            >
              上一步
            </button>
            <button
              class="next-button"
              type="button"
              :disabled="!canContinue || isSubmitting"
              @click="nextStep"
            >
              {{
                isSubmitting
                  ? "AI 分析中"
                  : currentStep === 5
                  ? "送出並分析"
                  : "繼續"
              }}
            </button>
          </div>
        </section>

        <aside
          class="response-card"
          aria-live="polite"
          :aria-busy="isSubmitting"
        >
          <div class="response-heading">
            <div>
              <h2>AI 分析結果</h2>
            </div>
            <span class="response-status">{{
              agentResult ? "已完成" : isSubmitting ? "分析中" : "未建立"
            }}</span>
          </div>

          <div v-if="isSubmitting" class="response-empty">
            <span
              class="empty-symbol loading-spinner"
              aria-hidden="true"
            ></span>
            <h3>正在整理你的學習規劃</h3>
          </div>
          <div
            v-else-if="submitError"
            class="response-empty response-error"
            role="alert"
          >
            <span class="empty-symbol" aria-hidden="true">!</span>
            <h3>暫時無法取得回應</h3>
            <p>{{ submitError }}</p>
          </div>
          <div
            v-else-if="agentResult"
            class="response-result"
            @click="handleMaterialClick"
          >
            <div class="response-markdown" v-html="agentMarkdownHtml"></div>
          </div>
          <div v-else class="response-empty">
            <span class="empty-symbol" aria-hidden="true">
              <i class="fa-solid fa-feather"></i>
            </span>
            <h3>尚未建立 AI 回應</h3>
          </div>

          <router-link
            v-if="agentResult && !isSubmitting"
            class="map-link-button"
            to="/learning-map"
          >
            查看學習地圖
          </router-link>
        </aside>
      </section>
    </Transition>

    <ConfirmDialog
      :visible="Boolean(deleteConfirmPlan)"
      title="刪除這份學習計劃？"
      message="刪除後，對應的學習地圖與只屬於此計劃的成就也會移除。若教材同時屬於其他計劃，該成就會保留。此動作無法復原。"
      confirm-text="刪除計劃"
      cancel-text="保留計劃"
      :danger="true"
      :loading="isDeletingPlan"
      loading-text="正在刪除…"
      @cancel="cancelDeletePlan"
      @confirm="confirmDeletePlan"
    />
  </main>
</template>

<script>
import { computed, reactive, ref } from "vue";
import { useStore } from "vuex";

import questionsData from "@/assets/questionsData.json";
import ConfirmDialog from "@/components/ConfirmDialog.vue";

export default {
  name: "PlanPage",
  components: { ConfirmDialog },
  setup() {
    const store = useStore();
    const learningPlans = computed(() => store.state.learningPlans);
    const selectedPlan = ref(
      store.state.learningPlan || store.state.learningPlans[0] || null
    );
    const isCreating = ref(false);
    const currentStep = ref(1);
    const isSubmitting = ref(false);
    const submitError = ref("");
    const deleteError = ref("");
    const isDeletingPlan = ref(false);
    const deleteConfirmPlan = ref(null);
    const agentResult = ref("");
    const questions = questionsData;

    const answers = reactive({
      topicType: "",
      customTopic: "",
      experience: "",
      goals: [],
      customGoal: "",
      methods: [],
      hours: "",
    });

    const currentQuestion = computed(
      () => questions[currentStep.value - 1] || questions[0]
    );
    const topics = questions[0].options;
    const experienceLevels = questions[1].options;
    const goals = questions[2].options;
    const methods = questions[3].options;
    const weeklyHours = questions[4].options;

    const labelFor = (options, value) =>
      options.find((option) => option.value === value)?.label || "";

    const escapeHtml = (value) =>
      value
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");

    const renderInlineMarkdown = (value) => {
      const codeSpans = [];
      let html = escapeHtml(value).replace(/`([^`]+)`/g, (_match, code) => {
        const token = `@@CODE${codeSpans.length}@@`;
        codeSpans.push(`<code>${code}</code>`);
        return token;
      });

      html = html
        .replace(
          /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
          '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>'
        )
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, "$1<em>$2</em>");

      return html.replace(
        /@@CODE(\d+)@@/g,
        (_match, index) => codeSpans[index]
      );
    };

    const renderMarkdown = (markdown) => {
      const lines = String(markdown || "")
        .replace(/\r/g, "")
        .split("\n");
      const blocks = [];
      let paragraph = [];
      let listItems = [];
      let listType = "";
      let codeLines = [];
      let inCode = false;

      const flushParagraph = () => {
        if (paragraph.length) {
          blocks.push(
            `<p>${paragraph.map(renderInlineMarkdown).join("<br>")}</p>`
          );
          paragraph = [];
        }
      };
      const flushList = () => {
        if (listItems.length) {
          blocks.push(
            `<${listType}>${listItems
              .map((item) => `<li>${renderInlineMarkdown(item)}</li>`)
              .join("")}</${listType}>`
          );
          listItems = [];
          listType = "";
        }
      };
      const cellsFromRow = (row) =>
        row
          .trim()
          .replace(/^\|/, "")
          .replace(/\|$/, "")
          .split("|")
          .map((cell) => cell.trim());

      for (let index = 0; index < lines.length; index += 1) {
        const line = lines[index];

        if (line.trim().startsWith("```")) {
          flushParagraph();
          flushList();
          if (inCode) {
            blocks.push(
              `<pre><code>${escapeHtml(codeLines.join("\n"))}</code></pre>`
            );
            codeLines = [];
          }
          inCode = !inCode;
          continue;
        }
        if (inCode) {
          codeLines.push(line);
          continue;
        }
        if (!line.trim()) {
          flushParagraph();
          flushList();
          continue;
        }

        const tableSeparator = lines[index + 1] || "";
        if (
          line.includes("|") &&
          /^\s*\|?\s*:?-{3,}.*\|/.test(tableSeparator)
        ) {
          flushParagraph();
          flushList();
          const headers = cellsFromRow(line);
          const rows = [];
          index += 2;
          while (index < lines.length && lines[index].includes("|")) {
            rows.push(cellsFromRow(lines[index]));
            index += 1;
          }
          index -= 1;
          blocks.push(
            `<div class="markdown-table-wrap"><table><thead><tr>${headers
              .map((cell) => `<th>${renderInlineMarkdown(cell)}</th>`)
              .join("")}</tr></thead><tbody>${rows
              .map(
                (row) =>
                  `<tr>${headers
                    .map(
                      (_header, cellIndex) =>
                        `<td>${renderInlineMarkdown(row[cellIndex] || "")}</td>`
                    )
                    .join("")}</tr>`
              )
              .join("")}</tbody></table></div>`
          );
          continue;
        }

        const heading = line.match(/^(#{1,4})\s+(.+)$/);
        if (heading) {
          flushParagraph();
          flushList();
          const level = heading[1].length;
          blocks.push(
            `<h${level}>${renderInlineMarkdown(heading[2])}</h${level}>`
          );
          continue;
        }

        const unorderedItem = line.match(/^\s*[-*+]\s+(.+)$/);
        const orderedItem = line.match(/^\s*\d+[.)]\s+(.+)$/);
        if (unorderedItem || orderedItem) {
          flushParagraph();
          const nextType = orderedItem ? "ol" : "ul";
          if (listType && listType !== nextType) flushList();
          listType = nextType;
          listItems.push((unorderedItem || orderedItem)[1]);
          continue;
        }

        flushList();
        const quote = line.match(/^>\s?(.*)$/);
        if (quote) {
          flushParagraph();
          blocks.push(
            `<blockquote>${renderInlineMarkdown(quote[1])}</blockquote>`
          );
          continue;
        }
        if (/^\s*([-*_]\s*){3,}$/.test(line)) {
          flushParagraph();
          blocks.push("<hr>");
          continue;
        }
        paragraph.push(line);
      }

      if (inCode)
        blocks.push(
          `<pre><code>${escapeHtml(codeLines.join("\n"))}</code></pre>`
        );
      flushParagraph();
      flushList();
      return blocks.join("");
    };

    const agentMarkdownHtml = computed(() => renderMarkdown(agentResult.value));
    const selectedPlanHtml = computed(() =>
      renderMarkdown(selectedPlan.value?.result || "")
    );

    const planKey = (plan) =>
      String(
        plan._id ||
          plan.id ||
          `${plan.topic || "plan"}-${plan.updatedAt || plan.created_at || ""}`
      );
    const isSelectedPlan = (plan) =>
      selectedPlan.value && planKey(plan) === planKey(selectedPlan.value);
    const selectPlan = (plan) => {
      selectedPlan.value = plan;
    };
    const formatPlanDate = (value) => {
      if (!value) return "日期未提供";
      const date = new Date(value);
      return Number.isNaN(date.getTime())
        ? "日期未提供"
        : date.toLocaleDateString("zh-TW");
    };

    const startNewPlan = () => {
      currentStep.value = 1;
      submitError.value = "";
      agentResult.value = "";
      answers.topicType = "";
      answers.customTopic = "";
      answers.experience = "";
      answers.goals = [];
      answers.customGoal = "";
      answers.methods = [];
      answers.hours = "";
      isCreating.value = true;
    };

    const cancelNewPlan = () => {
      if (isSubmitting.value) return;
      isCreating.value = false;
      submitError.value = "";
    };

    const requestDeletePlan = (plan) => {
      if (isDeletingPlan.value || !plan) return;
      deleteError.value = "";
      deleteConfirmPlan.value = plan;
    };

    const cancelDeletePlan = () => {
      if (!isDeletingPlan.value) deleteConfirmPlan.value = null;
    };

    const confirmDeletePlan = async () => {
      const plan = deleteConfirmPlan.value;
      if (isDeletingPlan.value || !plan) return;

      isDeletingPlan.value = true;
      deleteError.value = "";
      try {
        const deleted = await store.dispatch("deleteLearningPlan", plan);
        if (!deleted) {
          deleteError.value =
            store.state.syncError || "刪除計劃失敗，請稍後再試。";
          deleteConfirmPlan.value = null;
          return;
        }
        deleteConfirmPlan.value = null;
        selectedPlan.value = store.state.learningPlans[0] || null;
      } finally {
        isDeletingPlan.value = false;
      }
    };

    const handleMaterialClick = (
      event,
      topic = selectedPlan.value?.topic || "",
      planId = selectedPlan.value?._id || selectedPlan.value?.id || ""
    ) => {
      const link = event.target.closest("a[href]");
      if (!link || !event.currentTarget.contains(link)) return;

      const href = link.href;
      if (!/^https?:$/.test(new URL(href).protocol)) return;

      const material = {
        id: href,
        href,
        title: link.textContent.trim() || href,
        topic,
        planId,
      };
      const alreadyCompleted = store.state.achievements.some(
        (item) => item.id === material.id
      );
      store.commit("completeMaterial", material);
      if (!alreadyCompleted) store.dispatch("saveAchievement", material);
    };

    const canContinue = computed(() => {
      if (currentStep.value === 1) {
        return answers.topicType === "custom"
          ? answers.customTopic.trim().length > 0
          : Boolean(answers.topicType);
      }

      if (currentStep.value === 2) return Boolean(answers.experience);

      if (currentStep.value === 3) {
        return answers.goals.length > 0 || answers.customGoal.trim().length > 0;
      }

      if (currentStep.value === 4) return answers.methods.length > 0;

      return Boolean(answers.hours);
    });

    const selectTopic = (value) => {
      answers.topicType = value;
      answers.customTopic = "";
    };

    const toggleSelection = (key, value) => {
      const selected = answers[key];
      answers[key] = selected.includes(value)
        ? selected.filter((item) => item !== value)
        : [...selected, value];
    };

    const submitAnswers = async () => {
      isSubmitting.value = true;
      submitError.value = "";

      const topic =
        answers.topicType === "custom"
          ? answers.customTopic.trim()
          : labelFor(topics, answers.topicType);

      const selectedGoals = goals
        .filter((goal) => answers.goals.includes(goal.value))
        .map((goal) => goal.label);

      if (answers.customGoal.trim())
        selectedGoals.push(answers.customGoal.trim());

      const selectedMethods = methods
        .filter((method) => answers.methods.includes(method.value))
        .map((method) => method.label);

      const userPrompt = [
        `學習主題：${topic}`,
        `熟悉程度：${labelFor(experienceLevels, answers.experience)}`,
        `學習目標：${selectedGoals.join("、")}`,
        `偏好的學習方式：${selectedMethods.join("、")}`,
        `每週可投入時間：${labelFor(weeklyHours, answers.hours)}`,
        "請依照以上需求分析適合的技術模組，並搜尋推薦教材，整理成階段式學習路線。地圖節點標題只寫學習主題與耗時，不要加階段序號、Week、Phase 或 Milestone。",
      ].join("\n");

      try {
        const response = await fetch("/api/call-agent", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ user_prompt: userPrompt }),
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
          throw new Error(data.error || `後端回應錯誤（${response.status}）`);
        }

        if (!data.result) throw new Error("Agent 沒有回傳學習規劃結果。");

        agentResult.value = data.result;
        const plan = {
          id: `local-${Date.now()}`,
          topic,
          result: data.result,
          updatedAt: new Date().toISOString(),
        };
        selectedPlan.value = plan;
        const savedPlan = await store.dispatch("saveLearningPlan", plan);
        if (savedPlan) {
          selectedPlan.value = savedPlan;
        } else {
          store.commit("setLearningPlan", plan);
        }
        isCreating.value = false;
        store.commit("showToast", {
          title: "學習計劃建立成功",
          message: "AI 分析結果已加入你的計劃清單。",
        });
      } catch (error) {
        submitError.value = error.message || "無法連線到後端 Agent。";
      } finally {
        isSubmitting.value = false;
      }
    };

    const nextStep = async () => {
      if (!canContinue.value || isSubmitting.value) return;

      if (currentStep.value < 5) currentStep.value += 1;
      else await submitAnswers();
    };

    const previousStep = () => {
      if (currentStep.value > 1) currentStep.value -= 1;

      submitError.value = "";
      agentResult.value = "";
    };

    return {
      learningPlans,
      selectedPlan,
      selectedPlanHtml,
      isCreating,
      currentStep,
      isSubmitting,
      submitError,
      deleteError,
      isDeletingPlan,
      deleteConfirmPlan,
      agentResult,
      agentMarkdownHtml,
      planKey,
      isSelectedPlan,
      selectPlan,
      formatPlanDate,
      startNewPlan,
      cancelNewPlan,
      requestDeletePlan,
      cancelDeletePlan,
      confirmDeletePlan,
      handleMaterialClick,
      currentQuestion,
      answers,
      topics,
      experienceLevels,
      goals,
      methods,
      weeklyHours,
      canContinue,
      labelFor,
      selectTopic,
      toggleSelection,
      nextStep,
      previousStep,
    };
  },
};
</script>

<style lang="scss" scoped>
.page {
  position: relative;
  min-height: calc(100vh - 98px);
  overflow: hidden;
  padding: 20px;
  color: #272b32;
  text-align: left;
  background: #f6f1e6;
  isolation: isolate;
}

.ambient {
  position: absolute;
  z-index: -1;
  border-radius: 50%;
  pointer-events: none;
}
.ambient-one {
  width: 500px;
  height: 500px;
  top: -280px;
  right: -100px;
  background: #e8eddf;
}
.ambient-two {
  width: 360px;
  height: 360px;
  bottom: -260px;
  left: -130px;
  background: #e8eee4;
}

.page-heading {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  max-width: 1200px;
  height: 82px;
  margin: 0 auto;
  gap: 11px;
}
.brand-mark {
  display: grid;
  width: 37px;
  height: 37px;
  place-items: center;
  border-radius: 12px 12px 12px 4px;
  color: #fff;
  background: #526a84;
  font-size: 19px;
}
.brand-name {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.08em;
}
.brand-caption {
  margin: 3px 0 0;
  color: #96a197;
  font-size: 8px;
  letter-spacing: 0.16em;
}
.heading-note {
  margin-left: auto;
  color: #8b968d;
  font-size: 12px;
  letter-spacing: 0.1em;
}

.planner-layout {
  width: 100%;
  display: grid;
  grid-template-columns: 40% 60%;
  gap: 20px;
  align-items: center;
  max-width: 1200px;
  min-height: 660px;
  margin: 0 auto;
}
.intro-panel {
  position: relative;
  padding: 20px 0 28px;
}
.intro-topline {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 26px;
  color: #829287;
  font-size: 9px;
  letter-spacing: 0.19em;
}
.intro-topline span {
  width: 23px;
  height: 1px;
  background: #96a995;
}
.intro-panel h1 {
  margin: 0;
  font-size: clamp(33px, 3.4vw, 47px);
  font-weight: 500;
  line-height: 1.42;
  letter-spacing: 0.04em;
}
.intro-copy {
  margin: 18px 0 0;
  color: #7d8b82;
  font-size: 13px;
  line-height: 2;
  letter-spacing: 0.04em;
}
.journey-art {
  position: relative;
  height: 205px;
  max-width: 365px;
  margin: 22px auto 17px;
  overflow: hidden;
}
.sun {
  position: absolute;
  top: 22px;
  left: 53%;
  width: 81px;
  height: 81px;
  border-radius: 50%;
  background: #e4bf85;
  opacity: 0.82;
}
.hill {
  position: absolute;
  bottom: -57px;
  border-radius: 50% 50% 0 0;
}
.hill-back {
  left: -35px;
  width: 300px;
  height: 170px;
  transform: rotate(-9deg);
  background: #d6e1d1;
}
.hill-front {
  right: -49px;
  bottom: -76px;
  width: 320px;
  height: 195px;
  transform: rotate(9deg);
  background: #a9c0aa;
}
.little-path {
  position: absolute;
  right: 75px;
  bottom: -43px;
  width: 87px;
  height: 125px;
  border: 12px solid #f4f5ef;
  border-bottom: 0;
  border-left-color: transparent;
  border-radius: 50% 50% 0 0;
  transform: rotate(37deg);
  opacity: 0.85;
}
.art-star {
  position: absolute;
  z-index: 1;
  color: #fffefa;
}
.star-one {
  top: 41px;
  left: 14%;
  font-size: 18px;
}
.star-two {
  top: 26px;
  right: 13%;
  color: #829a7f;
  font-size: 15px;
}
.art-note {
  position: absolute;
  z-index: 2;
  right: 12px;
  bottom: 15px;
  color: #f9fbf6;
  font-size: 17px;
  line-height: 1.55;
  letter-spacing: 0.08em;
  transform: rotate(-5deg);
}
.aside-footnote {
  display: flex;
  align-items: center;
  gap: 9px;
  color: #879389;
  font-size: 10px;
  letter-spacing: 0.04em;
}
.footnote-icon {
  color: #97aa91;
  font-size: 15px;
}

.question-card {
  width: 100%;
  min-height: 600px;
  padding: 36px 42px 26px;
  border: 1px solid rgba(226, 231, 222, 0.9);
  border-radius: 19px;
  background: rgba(255, 254, 250, 0.96);
  box-shadow: 0 20px 60px rgba(63, 86, 68, 0.08);
  position: relative;
}
.card-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.step-label {
  color: #526a84;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.19em;
}
.step-count {
  color: #96a097;
  font-size: 11px;
  letter-spacing: 0.08em;
}
.step-count i {
  padding: 0 5px;
  color: #c8cec5;
  font-style: normal;
}
.progress-track {
  height: 3px;
  margin-top: 14px;
  overflow: hidden;
  border-radius: 9px;
  background: #edf0e9;
}
.progress-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #526a84;
  transition: width 0.25s ease;
}
.question-content {
  min-height: 430px;
  padding-top: 30px;
}
.question-kicker {
  margin: 0 0 10px;
  color: #8d9a8e;
  font-size: 11px;
  letter-spacing: 0.12em;
}
.question-content h2,
.completion-view h2 {
  margin: 0;
  color: #272b32;
  font-size: clamp(24px, 2.25vw, 30px);
  font-weight: 500;
  line-height: 1.5;
  letter-spacing: 0.04em;
}
.mobile-break {
  display: none;
}
.question-hint {
  margin: 9px 0 20px;
  color: #929c94;
  font-size: 12px;
  line-height: 1.7;
}
.options-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin: 20px 0;
}
.option-card {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
  border: 1px solid #e5dfd4;
  border-radius: 10px;
  color: #272b32;
  background: #fff;
  text-align: left;
  cursor: pointer;
  transition: all 0.2s ease;
}
.option-card:hover {
  border-color: #a7b9a5;
  transform: translateY(-1px);
}
.option-card.chosen {
  border-color: #6f8d76;
  background: #f1f5ef;
}
.option-icon {
  display: grid;
  flex: 0 0 auto;
  width: 36px;
  height: 36px;
  place-items: center;
  border-radius: 10px;
  color: #62806b;
  background: #edf2ea;
  font-size: 18px;
}
.option-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 5px;
}
.option-copy strong {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.02em;
}
.option-copy small {
  color: #909a92;
  font-size: 10px;
  line-height: 1.55;
}
.topic-card,
.goal-card,
.method-card {
  min-height: 73px;
  gap: 11px;
  padding: 12px 34px 12px 13px;
}
.check-mark {
  position: absolute;
  top: 9px;
  right: 10px;
  display: grid;
  width: 16px;
  height: 16px;
  place-items: center;
  border: 1px solid #dce3d9;
  border-radius: 5px;
  color: transparent;
  background: #fff;
  font-size: 10px;
}
.chosen .check-mark {
  border-color: #688671;
  color: #fff;
  background: #688671;
}
.topic-input-wrap {
  display: flex;
  width: 100%;
  min-width: 0;
  align-items: center;
  height: 45px;
  margin-bottom: 12px;
  padding: 0 12px;
  border: 1px solid #e5dfd4;
  border-radius: 9px;
  background: #fff;
  font-size: 11px;
  display: flex;
  align-items: center;
  transition: all 0.2s ease;
}
.input-sparkle {
  margin-right: 9px;
  color: #8da28c;
  font-size: 14px;
}
.topic-input-wrap input,
.optional-input input {
  min-width: 0;
  flex: 1;
  border: 0;
  outline: 0;
  color: #272b32;
  background: transparent;
  font: inherit;
  font-size: 11px;
}

.topic-input-wrap input {
  width: 100%;
  height: 100%;
  margin: 0;
  padding: 0;
  box-shadow: none;
}

.input-shortcut {
  color: #a0aaa1;
  font-size: 9px;
  white-space: nowrap;
}
.options-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.list-card {
  min-height: 61px;
  gap: 14px;
  padding: 10px 15px;
}
.level-number {
  display: grid;
  width: 31px;
  height: 31px;
  flex: 0 0 auto;
  place-items: center;
  border-radius: 9px;
  color: #78917a;
  background: #f0f3ed;
  font-size: 12px;
}
.list-card .option-copy {
  gap: 4px;
}
.list-card .option-copy strong {
  font-size: 12px;
}
.list-card .option-copy small {
  font-size: 10px;
}
.radio-mark {
  display: grid;
  width: 17px;
  height: 17px;
  flex: 0 0 auto;
  place-items: center;
  margin-left: auto;
  border: 1px solid #d8dfd5;
  border-radius: 50%;
}
.radio-mark span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: transparent;
}
.chosen .radio-mark {
  border-color: #688671;
}
.chosen .radio-mark span {
  background: #688671;
}
.optional-input {
  display: flex;
  align-items: stretch;
  flex-direction: column;
  gap: 7px;
  margin-top: 8px;
  padding: 0;
  color: #8c978e;
  font-size: 10px;
}
.optional-input span {
  flex: none;
}
.goal-options .goal-card,
.method-options .method-card {
  min-height: 84px;
}
.time-card {
  min-height: 62px;
}
.time-symbol {
  display: grid;
  width: 32px;
  height: 32px;
  flex: 0 0 auto;
  place-items: center;
  border-radius: 9px;
  color: #698570;
  background: #edf2ea;
  font-size: 19px;
}
.card-footer {
  width: 85%;
  display: flex;
  justify-content: center;
  align-items: center;
  justify-content: space-between;
  position: absolute;
  bottom: 0px;
  left: 50%;
  transform: translate(-50%, -50%);
}
.back-button,
.next-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  border: 0;
  cursor: pointer;
  transition: all 0.2s ease;
}
.back-button {
  padding: 9px 0;
  color: #89958b;
  background: transparent;
  font-size: 11px;
}
.back-button:disabled {
  opacity: 0.35;
  cursor: default;
}
.back-button:not(:disabled):hover {
  color: #354d65;
}
.footer-note {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #a1aaa1;
  font-size: 9px;
  text-align: center;
}
.lock-icon {
  color: #88a087;
}
.next-button {
  min-width: 118px;
  padding: 12px 15px;
  border-radius: 8px;
  color: #fff;
  background: #354d65;
  font-size: 11px;
  letter-spacing: 0.04em;
  transition: all 0.3s ease;
}
.next-button:hover:not(:disabled) {
  background: #284837;
}
.next-button:disabled {
  opacity: 0.38;
  cursor: not-allowed;
}
.next-button span {
  font-size: 14px;
}

.completion-view {
  display: flex;
  min-height: 535px;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
}
.completion-icon {
  display: grid;
  width: 48px;
  height: 48px;
  place-items: center;
  margin-bottom: 19px;
  border-radius: 15px;
  color: #fff;
  background: #78927c;
  font-size: 24px;
}
.completion-view h2 {
  font-size: 29px;
}
.completion-copy {
  margin: 8px 0 18px;
  color: #89958c;
  font-size: 12px;
}
.summary-card {
  width: 100%;
  padding: 7px 18px;
  border: 1px solid #e7ebe4;
  border-radius: 11px;
  background: #fbfcf9;
}
.summary-heading {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 0;
  color: #587561;
  font-size: 12px;
}
.summary-heading span {
  color: #829a80;
}
.summary-row {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding: 10px 0;
  border-top: 1px solid #edf0eb;
  font-size: 11px;
}
.summary-row > span {
  flex: 0 0 auto;
  color: #96a097;
}
.summary-row > strong {
  color: #435b4b;
  font-weight: 500;
  text-align: right;
}
.completion-actions {
  display: flex;
  width: 100%;
  align-items: center;
  justify-content: space-between;
  margin-top: 17px;
}
.submit-error {
  margin: 10px 0 0;
  color: #a14e43;
  font-size: 11px;
  line-height: 1.7;
  text-align: right;
}
.agent-result {
  width: 100%;
  margin-top: 16px;
  padding: 14px 16px;
  border-radius: 10px;
  color: #272b32;
  background: #f3f6f0;
}
.agent-result h3 {
  margin: 0 0 8px;
  color: #587561;
  font-size: 12px;
  font-weight: 600;
}
.agent-result pre {
  max-height: 260px;
  margin: 0;
  overflow: auto;
  color: #59675d;
  font-size: 11px;
  line-height: 1.8;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.page-footer {
  display: flex;
  max-width: 1200px;
  justify-content: space-between;
  margin: 4px auto 0;
  color: #a1aaa1;
  font-size: 8px;
  letter-spacing: 0.13em;
}
.page-footer span:last-child {
  font-size: 9px;
  letter-spacing: 0.04em;
}

button:focus-visible,
input:focus-visible {
  outline: 3px solid rgba(112, 143, 118, 0.35);
  outline-offset: 2px;
}

@media (max-width: 1000px) {
  .plan-page {
    padding-right: 4vw;
    padding-left: 4vw;
  }
  .planner-layout {
    grid-template-columns: minmax(205px, 0.65fr) minmax(500px, 1.35fr);
    gap: 30px;
  }
  .question-card {
    padding-right: 30px;
    padding-left: 30px;
  }
  .intro-panel h1 {
    font-size: 36px;
  }
  .journey-art {
    height: 175px;
  }
}

@media (max-width: 760px) {
  .plan-page {
    min-height: calc(100vh - 80px);
    padding: 0 18px 22px;
  }
  .page-heading {
    height: 68px;
  }
  .planner-layout {
    display: flex;
    min-height: auto;
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  .intro-panel {
    display: grid;
    grid-template-columns: 1fr 105px;
    align-items: center;
    padding: 14px 2px 8px;
  }
  .intro-topline {
    grid-column: 1 / -1;
    margin-bottom: 8px;
    font-size: 8px;
  }
  .intro-panel h1 {
    font-size: 25px;
    line-height: 1.45;
  }
  .intro-copy {
    margin-top: 8px;
    font-size: 10px;
    line-height: 1.8;
  }
  .journey-art {
    width: 105px;
    height: 105px;
    grid-column: 2;
    grid-row: 2 / 4;
    margin: 0;
    border-radius: 50%;
  }
  .sun {
    top: 9px;
    left: 41px;
    width: 38px;
    height: 38px;
  }
  .hill-back {
    left: -20px;
    bottom: -84px;
    width: 110px;
    height: 120px;
  }
  .hill-front {
    right: -27px;
    bottom: -91px;
    width: 130px;
    height: 130px;
  }
  .little-path,
  .art-star,
  .art-note,
  .aside-footnote {
    display: none;
  }
  .question-card {
    min-height: 0;
    padding: 24px 20px 18px;
    border-radius: 15px;
  }
  .question-content {
    min-height: 0;
    padding-top: 24px;
  }
  .question-content h2,
  .completion-view h2 {
    font-size: 24px;
  }
  .mobile-break {
    display: block;
  }
  .question-hint {
    margin: 7px 0 17px;
    font-size: 11px;
  }
  .topic-card,
  .goal-card,
  .method-card {
    min-height: 68px;
    gap: 8px;
    padding: 10px 25px 10px 9px;
  }
  .option-icon {
    width: 30px;
    height: 30px;
    font-size: 16px;
  }
  .option-copy strong {
    font-size: 10px;
  }
  .option-copy small {
    font-size: 9px;
  }
  .check-mark {
    top: 7px;
    right: 7px;
    width: 14px;
    height: 14px;
  }
  .topic-input-wrap {
    height: 42px;
  }
  .list-card {
    min-height: 58px;
    gap: 10px;
    padding: 9px 11px;
  }
  .list-card .option-copy strong {
    font-size: 11px;
  }
  .list-card .option-copy small {
    font-size: 9px;
  }
  .level-number {
    width: 28px;
    height: 28px;
  }
  .optional-input {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }
  .optional-input input {
    width: 100%;
  }
  .card-footer {
    flex-wrap: wrap;
    padding-top: 14px;
  }
  .footer-note {
    order: 3;
    width: 100%;
    justify-content: center;
    padding-top: 3px;
  }
  .next-button {
    min-width: 108px;
    padding: 11px 13px;
  }
  .completion-view {
    min-height: 0;
    padding: 16px 0;
  }
  .summary-card {
    padding: 5px 12px;
  }
  .summary-row {
    font-size: 10px;
  }
  .page-footer {
    margin-top: 14px;
    font-size: 7px;
  }
}

@media (max-width: 390px) {
  .plan-page {
    padding-right: 12px;
    padding-left: 12px;
  }
  .question-card {
    padding-right: 14px;
    padding-left: 14px;
  }
  .options-grid {
    gap: 7px;
  }
  .topic-card,
  .goal-card,
  .method-card {
    min-height: 71px;
  }
  .option-copy small {
    font-size: 8px;
  }
  .footer-note {
    font-size: 8px;
  }
}

.plan-page {
  padding-top: 20px;
  background: #f6f1e6;
}

.plan-heading {
  max-width: 1200px;
  text-align: left;
  margin-bottom: 15px;
}

.plan-heading p {
  margin: 0;
  color: #8e9290;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.14em;
}

.plan-heading h1 {
  margin: 0;
  color: #272b32;
  font-size: 24px;
  font-weight: 750;
  letter-spacing: -0.03em;
  line-height: 1.35;
}

.plan-heading span {
  display: block;
  margin-top: 6px;
  color: #737b83;
  font-size: 12px;
}

.planner-layout {
  grid-template-columns: minmax(0, 1.08fr) minmax(320px, 0.92fr);
  gap: 18px;
  align-items: stretch;
  min-height: 0;
}

.question-card,
.response-card {
  min-width: 0;
  min-height: 620px;
  border: 1px solid #e5dfd4;
  border-radius: 17px;
  background: #fffdf8;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
}

.question-card {
  padding: 27px 29px 23px;
}

.question-content {
  min-height: 455px;
  padding-top: 27px;
}

.question-kicker {
  margin: 0 0 8px;
  color: #b9955d;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.question-content h2 {
  font-size: clamp(22px, 2vw, 27px);
  font-weight: 700;
  letter-spacing: -0.02em;
}

.response-card {
  display: flex;
  flex-direction: column;
  padding: 25px;
}

.response-heading {
  display: flex;
  align-items: center;
  gap: 11px;
  padding-bottom: 18px;
  border-bottom: 1px solid #eee9df;
}

.response-icon {
  display: grid;
  width: 36px;
  height: 36px;
  flex: 0 0 auto;
  place-items: center;
  border-radius: 11px;
  color: #526a84;
  background: #e8edf1;
  font-size: 16px;
}

.response-heading p {
  margin: 0 0 4px;
  color: #9a9f99;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.response-heading h2 {
  margin: 0;
  color: #272b32;
  font-size: 15px;
  font-weight: 750;
}

.response-status {
  margin-left: auto;
  padding: 5px 9px;
  border-radius: 999px;
  color: #737b83;
  background: #f2efe8;
  font-size: 10px;
  white-space: nowrap;
}

.response-empty {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px;
  text-align: center;
}

.response-empty .empty-symbol {
  display: grid;
  width: 52px;
  height: 52px;
  place-items: center;
  border-radius: 16px;
  color: #272b32;
  font-size: 36px;
}

.loading-spinner {
  position: relative;
  color: transparent;
}

.loading-spinner::after {
  width: 25px;
  height: 25px;
  border: 3px solid rgba(82, 106, 132, 0.2);
  border-top-color: #526a84;
  border-radius: 50%;
  content: "";
  animation: loading-spin 0.85s linear infinite;
}

@keyframes loading-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .loading-spinner::after {
    animation: none;
  }
}

.response-empty h3 {
  margin: 15px 0 0;
  color: #272b32;
  font-size: 16px;
}

.response-empty p {
  max-width: 300px;
  margin: 8px 0 0;
  color: #737b83;
  font-size: 11px;
  line-height: 1.8;
}

.response-error .empty-symbol {
  color: #a36c70;
}

.response-result {
  flex: 1;
  margin-top: 18px;
  overflow: auto;
}

.response-result pre {
  margin: 0;
  color: #41474d;
  font-size: 12px;
  line-height: 1.85;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

@media (max-width: 900px) {
  .planner-layout {
    grid-template-columns: 1fr;
  }

  .question-card,
  .response-card {
    min-height: 0;
  }

  .question-content {
    min-height: 0;
    padding-bottom: 28px;
  }

  .response-card {
    min-height: 300px;
  }
}

@media (max-width: 600px) {
  .plan-page {
    padding: 19px 13px 28px;
  }

  .plan-heading h1 {
    font-size: 22px;
  }

  .question-card,
  .response-card {
    padding: 20px 17px;
  }

  .question-content h2 {
    font-size: 21px;
  }
}

.plan-page {
  display: flex;
  height: 100%;
  min-height: 0;
  flex-direction: column;
  overflow: hidden;
  padding: 20px;
}

.plan-heading {
  width: 100%;
  max-width: none;
  align-self: flex-start;
  flex: 0 0 auto;
  margin: 0 0 13px;
  text-align: left;
}

.planner-layout {
  display: grid;
  flex: 1 1 auto;
  grid-template-columns: minmax(0, 1.08fr) minmax(300px, 0.92fr);
  grid-template-rows: minmax(0, 1fr);
  gap: 16px;
  align-items: stretch;
  min-height: 0;
  overflow: hidden;
}

.question-card,
.response-card {
  min-height: 0;
  overflow: hidden;
}

.question-card {
  height: 100%;
  max-height: none;
  align-self: stretch;
  display: flex;
  flex-direction: column;
  padding: 23px 25px 18px;
}

.question-content {
  flex: 0 1 auto;
  min-height: 0;
  overflow: visible;
  padding-top: 13px;
}

.card-footer {
  flex: 0 0 auto;
  margin-top: 8px;
  padding-top: 10px;
}

.response-card {
  height: 100%;
  padding: 22px;
}

.response-result {
  flex: 1 1 auto;
  min-height: 0;
  max-height: none;
  overflow: auto;
  overscroll-behavior: contain;
  scrollbar-color: #c8d1d9 transparent;
  scrollbar-width: thin;
}

.response-markdown {
  color: #41474d;
  font-size: 12px;
  line-height: 1.8;
  overflow-wrap: anywhere;
}

.response-markdown > :first-child {
  margin-top: 0;
}

.response-markdown h1,
.response-markdown h2,
.response-markdown h3,
.response-markdown h4 {
  margin: 1.15em 0 0.45em;
  color: #354d65;
  font-size: 1.12em;
  line-height: 1.45;
}

.response-markdown p {
  margin: 0 0 0.85em;
}

.response-markdown ul,
.response-markdown ol {
  margin: 0 0 0.9em;
  padding-left: 1.45em;
}

.response-markdown li + li {
  margin-top: 0.3em;
}

.response-markdown a {
  color: #526a84;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.response-markdown code {
  padding: 0.12em 0.35em;
  border-radius: 4px;
  color: #354d65;
  background: #e8edf1;
  font-size: 0.92em;
}

.response-markdown pre {
  max-width: 100%;
  margin: 0 0 0.9em;
  padding: 11px 13px;
  overflow: auto;
  border-radius: 8px;
  background: #f0eee8;
  white-space: pre;
}

.response-markdown pre code {
  padding: 0;
  color: #41474d;
  background: transparent;
}

.response-markdown blockquote {
  margin: 0 0 0.9em;
  padding: 0.2em 0 0.2em 0.9em;
  border-left: 3px solid #b9955d;
  color: #737b83;
}

.response-markdown hr {
  margin: 1em 0;
  border: 0;
  border-top: 1px solid #e5dfd4;
}

.markdown-table-wrap {
  max-width: 100%;
  margin-bottom: 0.9em;
  overflow-x: auto;
}

.response-markdown table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
  text-align: left;
}

.response-markdown th,
.response-markdown td {
  padding: 7px 9px;
  border: 1px solid #e5dfd4;
  vertical-align: top;
}

.response-markdown th {
  color: #354d65;
  background: #e8edf1;
}

.option-card:hover {
  border-color: #9aabba;
}

.option-card.chosen {
  border-color: #526a84;
  background: #e7ebef;
}

.chosen .check-mark {
  border-color: #526a84;
  background: #526a84;
}

.topic-input-wrap.selected {
  border-color: #526a84;
  background: #f2f5f7;
}

.radio-mark,
.chosen .radio-mark {
  border-color: #526a84;
}

.chosen .radio-mark span {
  background: #526a84;
}

.back-button {
  color: #526a84;
}

.next-button {
  color: #fffdf8;
  background: #354d65;
}

.next-button:hover:not(:disabled) {
  transform: translateY(-2px);
  background: #bad1e8;
  color: #272b32;
}

button:focus-visible,
input:focus-visible {
  outline-color: rgba(82, 106, 132, 0.38);
}

@media (max-width: 900px) {
  .plan-page {
    display: block;
    height: auto;
    min-height: 100%;
    overflow: visible;
    padding: 20px;
  }

  .planner-layout {
    display: grid;
    flex: none;
    grid-template-columns: minmax(0, 1fr);
    overflow: visible;
  }

  .question-card {
    height: auto;
    max-height: none;
    min-height: 0;
  }

  .question-content {
    flex: none;
    min-height: 0;
    overflow: visible;
  }

  .response-card {
    height: 360px;
    min-height: 0;
  }

  .response-result {
    max-height: none;
  }
}

@media (max-width: 600px) {
  .plan-page {
    padding: 18px 13px 24px;
  }

  .question-card,
  .response-card {
    padding: 18px 15px;
  }

  .question-content {
    max-height: none;
    overflow: visible;
  }

  .response-card {
    height: 330px;
  }
}

.topic-card,
.goal-card,
.method-card {
  min-height: 58px;
  padding-top: 8px;
  padding-bottom: 8px;
}

.goal-options .goal-card,
.method-options .method-card {
  min-height: 62px;
}

.list-card,
.time-card {
  min-height: 52px;
  padding-top: 7px;
  padding-bottom: 7px;
}

.topic-input-wrap {
  height: 40px;
  margin-bottom: 9px;
}

.topic-input-wrap:focus-within {
  border-color: #354d65;
  background: #e7ebef;
}

.topic-input-wrap input:focus,
.topic-input-wrap input:focus-visible {
  outline: none;
  box-shadow: none;
}

.question-content .question-hint {
  margin-bottom: 13px;
}

.optional-input {
  margin-top: 8px;
  padding: 0;
}

.optional-input .topic-input-wrap {
  margin-bottom: 0;
}

.card-footer {
  padding-top: 8px;
}

.back-button {
  padding-top: 6px;
  padding-bottom: 6px;
}

.next-button {
  min-height: 36px;
  padding: 8px 13px;
}

@media (max-height: 760px) and (min-width: 901px) {
  .plan-heading {
    margin-bottom: 8px;
  }

  .plan-heading h1 {
    margin-top: 3px;
    font-size: 22px;
  }

  .plan-heading span {
    margin-top: 3px;
    font-size: 11px;
  }

  .question-card,
  .response-card {
    padding: 15px 20px 12px;
  }

  .question-content {
    padding-top: 8px;
  }

  .topic-card,
  .goal-card,
  .method-card {
    min-height: 50px;
    padding-top: 6px;
    padding-bottom: 6px;
  }

  .goal-options .goal-card,
  .method-options .method-card {
    min-height: 54px;
  }

  .list-card,
  .time-card {
    min-height: 46px;
    padding-top: 5px;
    padding-bottom: 5px;
  }

  .question-content .question-hint {
    margin-top: 5px;
    margin-bottom: 9px;
  }

  .options-list,
  .options-grid {
    gap: 10px;
  }

  .card-footer {
    margin-top: 5px;
    padding-top: 6px;
  }

  .next-button {
    min-height: 32px;
    padding: 6px 11px;
  }
}

.map-link-button {
  display: flex;
  flex: 0 0 auto;
  min-height: 40px;
  align-items: center;
  justify-content: center;
  gap: 9px;
  margin-top: 13px;
  padding: 0 15px;
  border-radius: 10px;
  color: #fffdf8;
  background: #354d65;
  font-size: 11px;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.3s ease;
}

.map-link-button:hover {
  transform: translateY(-2px);
  background: #bad1e8;
  color: #272b32;
}

.map-link-button:focus-visible {
  outline: 3px solid rgba(82, 106, 132, 0.38);
  outline-offset: 2px;
}

.plan-page {
  display: flex;
  height: 100%;
  min-height: 0;
  flex-direction: column;
}

.plan-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 15px;
}

.plan-heading > div {
  align-self: flex-start;
}

.plan-heading h1 {
  margin: 0;
  font-size: 24px;
  line-height: 1.35;
}

.plan-floating-action {
  position: fixed;
  z-index: 1000;
  right: 28px;
  bottom: 24px;
  display: grid;
  width: 56px;
  height: 56px;
  place-items: center;
  border: 0;
  border-radius: 50%;
  color: #fffdf8;
  background: #354d65;
  box-shadow: 0 8px 22px rgba(38, 59, 80, 0.24);
  font-size: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.plan-floating-action:hover:not(:disabled) {
  transform: translateY(-2px);
  background: #bad1e8;
  color: #272b32;
}

.plan-floating-action:focus-visible {
  outline: 3px solid rgba(82, 106, 132, 0.4);
  outline-offset: 3px;
}

.plan-floating-action:disabled {
  cursor: wait;
  opacity: 0.65;
}

.plan-mode-enter-active,
.plan-mode-leave-active {
  transition: opacity 0.36s ease, transform 0.36s ease;
}

.plan-mode-enter-from {
  transform: translateY(14px) scale(0.99);
  opacity: 0;
}

.plan-mode-leave-to {
  transform: translateY(-8px) scale(0.99);
  opacity: 0;
}

.question-step-enter-active,
.question-step-leave-active {
  transition: opacity 0.32s ease, transform 0.32s ease;
}

.question-step-enter-from {
  transform: translateX(20px);
  opacity: 0;
}

.question-step-leave-to {
  transform: translateX(-16px);
  opacity: 0;
}

.plan-detail-content {
  display: flex;
  min-height: 0;
  flex: 1;
  flex-direction: column;
}

.plan-detail-enter-active,
.plan-detail-leave-active {
  transition: opacity 0.32s ease, transform 0.32s ease;
}

.plan-detail-enter-from {
  transform: translateX(18px);
  opacity: 0;
}

.plan-detail-leave-to {
  transform: translateX(-14px);
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .plan-mode-enter-active,
  .plan-mode-leave-active,
  .question-step-enter-active,
  .question-step-leave-active,
  .plan-detail-enter-active,
  .plan-detail-leave-active {
    transition: none;
  }

  .plan-mode-enter-from,
  .plan-mode-leave-to,
  .question-step-enter-from,
  .question-step-leave-to,
  .plan-detail-enter-from,
  .plan-detail-leave-to {
    transform: none;
  }
}

.plan-heading p {
  margin-top: 5px;
  font-size: 11px;
  font-weight: 400;
  letter-spacing: 0;
}

.create-plan-button,
.cancel-plan-button {
  display: inline-flex;
  min-height: 42px;
  flex: 0 0 auto;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 0 15px;
  border: 0;
  border-radius: 11px;
  color: #fffdf8;
  background: #354d65;
  font: inherit;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
}

.create-plan-button:hover,
.cancel-plan-button:hover:not(:disabled) {
  background: #263b50;
}

.create-plan-button > span {
  font-family: Arial, sans-serif;
  font-size: 22px;
  font-weight: 400;
  line-height: 1;
}

.cancel-plan-button {
  border: 1px solid #d8e0e5;
  color: #526a84;
  background: #fffdf8;
}

.cancel-plan-button:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.plans-workspace {
  display: grid;
  width: 100%;
  max-width: 1200px;
  min-height: 0;
  flex: 1;
  grid-template-columns: minmax(220px, 0.32fr) minmax(0, 1fr);
  gap: 16px;
  margin: 0 auto;
}

.plans-index,
.plan-detail-panel {
  min-width: 0;
  min-height: 0;
  border: 1px solid #e5dfd4;
  border-radius: 16px;
  background: #fffdf8;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
}

.plans-index {
  overflow: auto;
  padding: 15px 12px;
}

.plans-index-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 5px 12px;
  border-bottom: 1px solid #eee9df;
}

.plans-index-heading h2 {
  margin: 0;
  color: #354d65;
  font-size: 13px;
}

.plans-index-heading > span {
  display: grid;
  min-width: 24px;
  height: 24px;
  place-items: center;
  border-radius: 8px;
  color: #526a84;
  background: #e8edf1;
  font-size: 10px;
  font-weight: 700;
}

.plan-index-item {
  display: flex;
  width: 100%;
  min-width: 0;
  align-items: center;
  gap: 9px;
  margin-top: 8px;
  padding: 10px 8px;
  border: 1px solid transparent;
  border-radius: 11px;
  background: transparent;
  font: inherit;
  text-align: left;
  cursor: pointer;
  transition: all 0.3s ease;
}

.plan-index-item:hover,
.plan-index-item.selected {
  color: #354d65;
  background: #f6f1e6;
}

.plan-index-icon {
  display: grid;
  width: 32px;
  height: 32px;
  flex: 0 0 32px;
  place-items: center;
  color: #272b32;
  font-size: 12px;
}

.plan-index-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 3px;
}

.plan-index-copy strong,
.plan-index-copy small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.plan-index-copy strong {
  color: #272b32;
  font-size: 14px;
}

.plan-index-copy small {
  color: #272b32;
  font-size: 10px;
}

.plan-index-chevron {
  color: #a0a49f;
  font-size: 20px;
  line-height: 1;
}

.empty-plan-list,
.empty-plan-detail {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #737b83;
  text-align: center;
}

.empty-plan-list {
  min-height: 190px;
  padding: 18px 9px;
}

.empty-plan-list i,
.empty-plan-detail > i {
  font-size: 36px;
  color: #272b32;
}

.empty-plan-list p {
  margin: 9px 0 4px;
  color: #354d65;
  font-size: 11px;
  font-weight: 700;
}

.empty-plan-list small {
  font-size: 9px;
}

.plan-detail-panel {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 20px 23px;
}

.selected-plan-heading {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee9df;
}

.selected-plan-heading h2 {
  margin: 2px 0 3px;
  color: #354d65;
  font-size: 17px;
}

.selected-plan-heading small {
  color: #929895;
  font-size: 9px;
}

.plan-detail-eyebrow {
  margin: 0;
  color: #b9955d;
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.1em;
}

.selected-plan-heading .map-link-button {
  min-height: 36px;
  margin: 0;
  white-space: nowrap;
}

.plan-detail-actions {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  gap: 8px;
}

.delete-plan-button {
  min-height: 36px;
  padding: 0 12px;
  border: 1px solid #a73533;
  border-radius: 10px;
  color: #fff;
  background: #a73533;
  font: inherit;
  font-size: 10px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
}

.delete-plan-button:hover:not(:disabled) {
  transform: translateY(-2px);
  color: #a73533;
  background: #e0a2a1;
  border: 1px solid #e0a2a1;
}

.delete-plan-button:disabled {
  cursor: wait;
  opacity: 0.6;
}

.delete-plan-error {
  flex: 0 0 auto;
  margin: 10px 0 0;
  color: #995c52;
  font-size: 10px;
}

.selected-plan-result {
  min-height: 0;
  flex: 1;
  overflow: auto;
  padding: 15px 3px 5px;
}

.selected-plan-result :deep(.response-markdown) {
  color: #555d63;
}

.empty-plan-detail {
  min-height: 0;
  flex: 1;
  padding: 25px;
}

.empty-plan-detail h2 {
  margin: 15px 0 0;
  color: #354d65;
  font-size: 16px;
}

.empty-plan-detail p {
  margin: 6px 0 15px;
  font-size: 10px;
}

.empty-plan-detail .create-plan-button {
  margin-top: 20px;
}

@media (max-width: 760px) {
  .plan-page {
    height: auto;
    min-height: 100%;
    overflow: visible;
    padding: 18px 14px 28px;
  }

  .plan-heading h1 {
    font-size: 21px;
  }

  .plan-floating-action {
    right: 14px;
    bottom: 16px;
    width: 52px;
    height: 52px;
  }

  .plan-heading p {
    max-width: 235px;
    font-size: 9px;
    line-height: 1.5;
  }

  .create-plan-button,
  .cancel-plan-button {
    min-height: 38px;
    gap: 5px;
    padding: 0 10px;
    font-size: 10px;
  }

  .plans-workspace {
    grid-template-columns: minmax(0, 1fr);
    grid-template-rows: auto minmax(360px, 1fr);
    gap: 11px;
    overflow: visible;
  }

  .plans-index {
    max-height: 230px;
    padding: 11px 9px;
  }

  .plan-detail-panel {
    min-height: 360px;
    padding: 15px 13px;
  }

  .selected-plan-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }

  .plan-detail-actions {
    width: 100%;
  }

  .plan-detail-actions .map-link-button {
    flex: 1;
  }

  .selected-plan-heading h2 {
    font-size: 15px;
  }

  .planner-layout {
    grid-template-columns: minmax(0, 1fr);
  }

  .question-card,
  .response-card {
    min-height: auto;
  }
}
</style>
