<template>
  <div class="page">
    <section class="planner-layout" aria-label="建立個人學習計畫">
      <section class="question-card" aria-live="polite">
        <div v-if="!isComplete">
          <div class="card-topline">
            <span class="step-label"
              >STEP {{ String(currentStep).padStart(2, "0") }}</span
            >
            <span class="step-count"
              >{{ String(currentStep).padStart(2, "0") }} <i>/</i> 05</span
            >
          </div>
          <div class="progress-track" aria-label="問卷進度">
            <span :style="{ width: `${(currentStep / 5) * 100}%` }"></span>
          </div>

          <div class="question-content">
            <template v-if="currentStep === 1">
              <h2>你目前想學習什麼<br class="mobile-break" />技術或領域？</h2>
              <p class="question-hint">選一個方向，或輸入你自己的答案。</p>

              <div
                class="topic-input-wrap"
                :class="{ selected: answers.topicType === 'custom' }"
              >
                <span class="input-sparkle" aria-hidden="true">✳</span>
                <input
                  v-model.trim="answers.customTopic"
                  type="text"
                  placeholder="打字輸入，例如：Python、UI 設計…"
                  aria-label="輸入想學習的技術或領域"
                  @focus="answers.topicType = 'custom'"
                />
                <span class="input-shortcut">自由輸入</span>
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
              <h2>
                你對這項技術或領域<br class="mobile-break" />的熟悉程度如何？
              </h2>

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
              <h2>學會之後，你希望<br class="mobile-break" />完成什麼？</h2>
              <p class="question-hint">可以複選，也可以補充自己的目標。</p>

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
                <span>還有其他想完成的事嗎？</span>
                <input
                  v-model.trim="answers.customGoal"
                  type="text"
                  placeholder="選填，寫下你的目標…"
                />
              </label>
            </template>

            <template v-else-if="currentStep === 4">
              <h2>你喜歡透過什麼<br class="mobile-break" />方式學習？</h2>
              <p class="question-hint">挑選所有你感興趣的方式。</p>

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
              <h2>你預計每週花多少<br class="mobile-break" />時間學習？</h2>
              <p class="question-hint">選擇最接近目前生活安排的時數即可。</p>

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

          <div class="card-footer">
            <button
              class="back-button"
              type="button"
              :disabled="currentStep === 1"
              @click="previousStep"
            >
              <span aria-hidden="true">←</span> 上一步
            </button>
            <button
              class="next-button"
              type="button"
              :disabled="!canContinue"
              @click="nextStep"
            >
              {{ currentStep === 5 ? "完成設定" : "繼續" }}
              <span aria-hidden="true">{{
                currentStep === 5 ? "✓" : "→"
              }}</span>
            </button>
          </div>
        </div>

        <div v-else class="completion-view">
          <h2>學習計畫準備好了！</h2>

          <div class="summary-card">
            <div class="summary-heading">
              <strong>你的學習設定</strong>
            </div>
            <div class="summary-row">
              <span>學習主題</span><strong>{{ topicSummary }}</strong>
            </div>
            <div class="summary-row">
              <span>熟悉程度</span
              ><strong>{{
                labelFor(experienceLevels, answers.experience)
              }}</strong>
            </div>
            <div class="summary-row">
              <span>預期目標</span><strong>{{ goalSummary }}</strong>
            </div>
            <div class="summary-row">
              <span>學習方式</span><strong>{{ methodSummary }}</strong>
            </div>
            <div class="summary-row">
              <span>每週投入</span
              ><strong>{{ labelFor(weeklyHours, answers.hours) }}</strong>
            </div>
          </div>

          <div class="completion-actions">
            <button
              class="back-button"
              type="button"
              @click="
                isComplete = false;
                currentStep = 5;
              "
            >
              ← 返回修改
            </button>
            <button class="next-button" type="button" @click="restart">
              重新填寫 <span aria-hidden="true">↻</span>
            </button>
          </div>
        </div>
      </section>
    </section>
  </div>
</template>

<script>
export default {
  name: "PlanPage",
  data() {
    return {
      currentStep: 1,
      isComplete: false,
      answers: {
        topicType: "",
        customTopic: "",
        experience: "",
        goals: [],
        customGoal: "",
        methods: [],
        hours: "",
      },
      topics: [
        {
          value: "web",
          label: "網頁開發",
          description: "打造網站與網頁應用",
        },
        {
          value: "app",
          label: "APP 設計",
          description: "設計自己的應用程式",
        },
        {
          value: "agent",
          label: "AI Agent 架設",
          description: "設計能自主執行任務的 AI",
        },
        {
          value: "scraping",
          label: "網路爬蟲",
          description: "從網頁擷取與整理資料",
        },
      ],
      experienceLevels: [
        {
          value: "new",
          label: "完全沒接觸過",
          description: "我還不了解基本概念，想從零開始。",
        },
        {
          value: "beginner",
          label: "初學者",
          description: "我了解一些基本概念，但還不太能獨立使用。",
        },
        {
          value: "basic",
          label: "具備基礎",
          description: "我可以完成基本操作，希望進一步學習。",
        },
        {
          value: "experienced",
          label: "已有實作經驗",
          description: "我已經使用過，希望深入學習或改善實作能力。",
        },
      ],
      goals: [
        {
          value: "foundation",
          label: "建立基礎知識",
          description: "理解基本概念與語法。",
        },
        {
          value: "project",
          label: "實際開發專案",
          description: "透過實作建立應用程式。",
        },
        {
          value: "study",
          label: "準備課程或考試",
          description: "為學校課程或測驗做準備。",
        },
        {
          value: "career",
          label: "提升工作能力",
          description: "應用於工作或職涯需求。",
        },
      ],
      methods: [
        {
          value: "video",
          label: "影片教學",
          description: "透過影片示範與講解。",
        },
        {
          value: "reading",
          label: "文章與文件",
          description: "透過閱讀理解技術內容。",
        },
        {
          value: "practice",
          label: "實作與練習",
          description: "透過寫程式、練習題與操作學習。",
        },
        {
          value: "examples",
          label: "專案範例",
          description: "透過完整專案與實際案例學習。",
        },
      ],
      weeklyHours: [
        {
          value: "2-3",
          label: "每週 2～3 小時",
          description: "以零碎時間為主。",
        },
        {
          value: "4-5",
          label: "每週 4～5 小時",
          description: "可以安排固定學習時段。",
        },
        {
          value: "6-10",
          label: "每週 6～10 小時",
          description: "有較充裕的時間進行學習與實作。",
        },
        {
          value: "10+",
          label: "每週 10 小時以上",
          description: "希望集中時間進行深入學習。",
        },
      ],
    };
  },
  computed: {
    canContinue() {
      if (this.currentStep === 1) {
        return this.answers.topicType === "custom"
          ? this.answers.customTopic.trim().length > 0
          : this.answers.topicType.length > 0;
      }
      if (this.currentStep === 2) return Boolean(this.answers.experience);
      if (this.currentStep === 3)
        return (
          this.answers.goals.length > 0 ||
          this.answers.customGoal.trim().length > 0
        );
      if (this.currentStep === 4) return this.answers.methods.length > 0;
      return Boolean(this.answers.hours);
    },
    topicSummary() {
      if (this.answers.topicType === "custom") return this.answers.customTopic;
      return this.labelFor(this.topics, this.answers.topicType);
    },
    goalSummary() {
      const selected = this.goals
        .filter((goal) => this.answers.goals.includes(goal.value))
        .map((goal) => goal.label);
      if (this.answers.customGoal) selected.push(this.answers.customGoal);
      return selected.join("、");
    },
    methodSummary() {
      return this.methods
        .filter((method) => this.answers.methods.includes(method.value))
        .map((method) => method.label)
        .join("、");
    },
  },
  methods: {
    selectTopic(value) {
      this.answers.topicType = value;
      this.answers.customTopic = "";
    },
    toggleSelection(key, value) {
      const selected = this.answers[key];
      this.answers[key] = selected.includes(value)
        ? selected.filter((item) => item !== value)
        : [...selected, value];
    },
    labelFor(options, value) {
      const option = options.find((item) => item.value === value);
      return option ? option.label : "";
    },
    nextStep() {
      if (!this.canContinue) return;
      if (this.currentStep < 5) this.currentStep += 1;
      else this.isComplete = true;
    },
    previousStep() {
      if (this.currentStep > 1) this.currentStep -= 1;
    },
    restart() {
      this.currentStep = 1;
      this.isComplete = false;
      this.answers = {
        topicType: "",
        customTopic: "",
        experience: "",
        goals: [],
        customGoal: "",
        methods: [],
        hours: "",
      };
    },
  },
};
</script>

<style lang="scss" scoped>
$ink: #243a32;
$muted: #819087;
$green: #527765;
$green-dark: #365b49;
$line: #e5e9e2;
$paper: #fffefa;

.page {
  position: relative;
  min-height: calc(100vh - 98px);
  overflow: hidden;
  padding: 0 7.3vw 30px;
  color: $ink;
  text-align: left;
  background: #f4f5ef;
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
  background: $green;
  font-family: serif;
  font-size: 19px;
}
.brand-name {
  margin: 0;
  font-family: serif;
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
  display: grid;
  grid-template-columns: minmax(250px, 0.72fr) minmax(540px, 1.28fr);
  gap: clamp(35px, 6vw, 88px);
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
  font-family: serif;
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
  font-family: serif;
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
}
.card-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.step-label {
  color: $green;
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
  background: #78927c;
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
  color: $ink;
  font-family: serif;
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
}
.option-card {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
  border: 1px solid $line;
  border-radius: 10px;
  color: $ink;
  background: #fff;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.18s ease, background 0.18s ease,
    transform 0.18s ease;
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
  align-items: center;
  height: 45px;
  margin-bottom: 12px;
  padding: 0 12px;
  border: 1px solid $line;
  border-radius: 9px;
  background: #fff;
  transition: border-color 0.18s ease, background 0.18s ease;
}
.topic-input-wrap.selected {
  border-color: #6f8d76;
  background: #f7f9f5;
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
  color: $ink;
  background: transparent;
  font: inherit;
  font-size: 11px;
}
.topic-input-wrap input::placeholder,
.optional-input input::placeholder {
  color: #b2bab2;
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
  font-family: serif;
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
  align-items: center;
  gap: 12px;
  margin-top: 12px;
  padding: 10px 12px;
  border-bottom: 1px solid $line;
  color: #8c978e;
  font-size: 10px;
}
.optional-input span {
  flex: 0 0 auto;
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
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding-top: 18px;
  border-top: 1px solid #eef0eb;
}
.back-button,
.next-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  border: 0;
  font-family: inherit;
  cursor: pointer;
  transition: background 0.18s ease, color 0.18s ease, opacity 0.18s ease;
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
  color: $green-dark;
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
  background: $green-dark;
  font-size: 11px;
  letter-spacing: 0.04em;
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
</style>
