<template>
  <button
    ref="trigger"
    class="guide-trigger"
    type="button"
    aria-label="開啟功能導覽"
    title="開啟功能導覽"
    :aria-expanded="open"
    aria-controls="feature-guide-dialog"
    @click="start"
  >
    <i class="fa-regular fa-compass" aria-hidden="true"></i>
    <span>功能導覽</span>
  </button>

  <Teleport to="body">
    <div v-if="open" class="guide-backdrop">
      <div class="guide-shield" aria-hidden="true"></div>
      <div v-if="!spotlight" class="guide-dim" aria-hidden="true"></div>
      <div
        class="guide-spotlight"
        :class="{ moving: spotlightMoving, active: Boolean(spotlight) }"
        :style="spotlight || initialSpotlight"
        aria-hidden="true"
      ></div>
      <section
        id="feature-guide-dialog"
        ref="dialog"
        class="guide-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="guide-title"
        aria-describedby="guide-description"
        tabindex="-1"
        @keydown="onKeydown"
      >
        <p class="guide-progress">
          功能導覽 {{ index + 1 }} / {{ steps.length }}
        </p>
        <h2 id="guide-title">{{ currentStep.title }}</h2>
        <p id="guide-description">{{ currentStep.description }}</p>
        <div class="guide-actions">
          <button
            v-if="!isLast"
            type="button"
            :disabled="isChangingStep"
            @click="finish"
          >
            略過
          </button>
          <button
            v-if="index > 0"
            type="button"
            :disabled="isChangingStep"
            @click="previous"
          >
            上一步
          </button>
          <button
            v-if="!isLast"
            class="guide-next"
            type="button"
            :disabled="isChangingStep"
            @click="next"
          >
            下一步
          </button>
          <button
            v-else
            class="guide-next"
            type="button"
            :disabled="isChangingStep"
            @click="finish"
          >
            完成
          </button>
        </div>
      </section>
    </div>
  </Teleport>
</template>

<script>
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
} from "vue";
import { useRoute, useRouter } from "vue-router";

const STORAGE_KEY = "learning-shiguang-guide-seen";

export default {
  name: "FeatureGuide",
  emits: ["open"],
  props: {
    isAuthenticated: { type: Boolean, default: false },
  },
  setup(props, { emit }) {
    const route = useRoute();
    const router = useRouter();
    const trigger = ref(null);
    const dialog = ref(null);
    const open = ref(false);
    const index = ref(0);
    const spotlight = ref(null);
    const spotlightMoving = ref(false);
    const isChangingStep = ref(false);
    const initialSpotlight = {
      left: "50%",
      top: "50%",
      width: "0px",
      height: "0px",
    };
    const steps = computed(() => {
      const items = [
        {
          title: "首頁與主要導覽",
          description:
            "從導覽選單回到首頁，並在登入後前往學習計畫、學習地圖和成就頁面。",
          target: "#sidebar-home",
          mobileTarget: "[data-guide='mobile-menu-trigger']",
          path: "/",
        },
      ];
      if (props.isAuthenticated) {
        items.push(
          {
            title: "學習計畫",
            description: "建立或查看你的學習計畫，整理想學的主題與教材。",
            target: "[data-guide='plan-content']",
            path: "/plan",
          },
          {
            title: "學習地圖",
            description:
              "用地圖方式瀏覽計畫中的教材，開啟教材後會記錄完成狀態。",
            target: "[data-guide='learning-map-content']",
            path: "/learning-map",
          }
        );
        items.push({
          title: "連勝天數",
          description: "首頁會依學習紀錄與教材完成日期，顯示目前連續學習天數。",
          target: "#home-streak",
          path: "/",
        });
        items.push({
          title: "教材成就",
          description: "查看各計畫的教材完成進度，也能從這裡開啟教材。",
          target: "[data-guide='achievement-content']",
          path: "/achievements",
        });
      } else {
        items.push({
          title: "登入以同步資料",
          description:
            "使用 Google 登入後，就能載入個人計畫、教材成就與學習紀錄。",
          target: "[data-guide='sign-in']",
          path: "/",
        });
      }
      items.push({
        title: "再次查看導覽",
        description: "需要時開啟側欄中的功能導覽，就能重新查看這些功能。",
        target: ".guide-trigger",
        mobileTarget: "[data-guide='mobile-menu-trigger']",
      });
      return items;
    });
    const currentStep = computed(
      () => steps.value[index.value] || steps.value[0]
    );
    const isLast = computed(() => index.value === steps.value.length - 1);
    let previousFocus = null;
    let targetElement = null;
    let observer = null;
    let frame = 0;
    let stepRequest = 0;

    function updateSpotlight() {
      if (!open.value || !targetElement?.isConnected) return;
      const rect = targetElement.getBoundingClientRect();
      if (
        rect.bottom <= 0 ||
        rect.top >= window.innerHeight ||
        rect.right <= 0 ||
        rect.left >= window.innerWidth
      ) {
        return;
      }
      const gap = 5;
      const left = Math.max(0, rect.left - gap);
      const top = Math.max(0, rect.top - gap);
      const right = Math.min(window.innerWidth, rect.right + gap);
      const bottom = Math.min(window.innerHeight, rect.bottom + gap);
      spotlight.value = {
        left: `${left}px`,
        top: `${top}px`,
        width: `${right - left}px`,
        height: `${bottom - top}px`,
      };
    }

    function queueSpotlight() {
      window.cancelAnimationFrame(frame);
      frame = window.requestAnimationFrame(updateSpotlight);
    }

    function waitForTarget(selector, requestId) {
      return new Promise((resolve) => {
        let attempts = 0;
        const check = () => {
          if (!open.value || requestId !== stepRequest || attempts >= 90) {
            resolve(null);
            return;
          }
          const element = document.querySelector(selector);
          const pageIsEntering = document.querySelector(".view-enter-active");
          if (element && !pageIsEntering) {
            resolve(element);
            return;
          }
          attempts += 1;
          window.requestAnimationFrame(check);
        };
        check();
      });
    }

    async function showStep() {
      const requestId = ++stepRequest;
      isChangingStep.value = true;
      observer?.disconnect();
      try {
        await nextTick();
        if (!open.value || !currentStep.value) return;
        if (currentStep.value.path && route.path !== currentStep.value.path) {
          await router.replace(currentStep.value.path);
        }

        const targetSelector =
          window.matchMedia("(max-width: 760px)").matches &&
          currentStep.value.mobileTarget
            ? currentStep.value.mobileTarget
            : currentStep.value.target;
        targetElement = await waitForTarget(targetSelector, requestId);
        if (!open.value || requestId !== stepRequest) return;
        if (targetElement) {
          targetElement.scrollIntoView({
            behavior: "smooth",
            block: "nearest",
            inline: "nearest",
          });
          observer = new ResizeObserver(queueSpotlight);
          observer.observe(targetElement);
          const hadSpotlight = Boolean(spotlight.value);
          if (!hadSpotlight) updateSpotlight();
          await nextTick();
          spotlightMoving.value = true;
          if (hadSpotlight) {
            window.requestAnimationFrame(updateSpotlight);
          } else {
            updateSpotlight();
          }
        } else {
          targetElement = null;
        }
        dialog.value?.focus();
      } finally {
        if (requestId === stepRequest) isChangingStep.value = false;
      }
    }

    function start() {
      if (open.value) return;
      previousFocus = document.activeElement;
      index.value = 0;
      spotlight.value = null;
      spotlightMoving.value = false;
      open.value = true;
      emit("open");
      try {
        localStorage.setItem(STORAGE_KEY, "true");
      } catch (_error) {
        // The guide remains available when browser storage is disabled.
      }
      showStep();
    }

    function finish() {
      open.value = false;
      spotlight.value = null;
      spotlightMoving.value = false;
      stepRequest += 1;
      observer?.disconnect();
      targetElement = null;
      nextTick(() => {
        const isVisible = (element) =>
          element?.isConnected &&
          window.getComputedStyle(element).visibility !== "hidden" &&
          element.getClientRects().length > 0;
        const focusTarget = isVisible(previousFocus)
          ? previousFocus
          : isVisible(trigger.value)
          ? trigger.value
          : document.querySelector("[data-guide='mobile-menu-trigger']");
        if (!focusTarget?.closest("[inert]")) focusTarget?.focus();
      });
    }

    function next() {
      if (isLast.value) return finish();
      index.value += 1;
      showStep();
    }

    function previous() {
      if (index.value === 0) return;
      index.value -= 1;
      showStep();
    }

    function onKeydown(event) {
      if (event.key === "Escape") {
        event.stopPropagation();
        finish();
        return;
      }
      if (event.key !== "Tab") return;
      const buttons = [...dialog.value.querySelectorAll("button")];
      const first = buttons[0];
      const last = buttons[buttons.length - 1];
      if (
        event.shiftKey &&
        (document.activeElement === first ||
          document.activeElement === dialog.value)
      ) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }

    watch(steps, (nextSteps) => {
      if (!nextSteps.length) {
        finish();
        return;
      }
      if (index.value >= nextSteps.length) index.value = nextSteps.length - 1;
      if (open.value) showStep();
    });

    onMounted(() => {
      window.addEventListener("resize", queueSpotlight);
      window.addEventListener("scroll", queueSpotlight, true);
      let alreadySeen = false;
      try {
        alreadySeen = localStorage.getItem(STORAGE_KEY) === "true";
      } catch (_error) {
        // If storage is unavailable, show the introduction for this visit.
      }
      if (!alreadySeen) start();
    });

    onBeforeUnmount(() => {
      window.removeEventListener("resize", queueSpotlight);
      window.removeEventListener("scroll", queueSpotlight, true);
      window.cancelAnimationFrame(frame);
      observer?.disconnect();
    });

    return {
      trigger,
      dialog,
      open,
      index,
      steps,
      currentStep,
      isLast,
      spotlight,
      spotlightMoving,
      initialSpotlight,
      isChangingStep,
      start,
      finish,
      next,
      previous,
      onKeydown,
    };
  },
};
</script>

<style lang="scss" scoped>
.guide-trigger {
  display: inline-flex;
  width: 100%;
  min-height: 38px;
  margin-bottom: 10px;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 0 10px;
  border: 1px solid rgba(255, 253, 248, 0.24);
  border-radius: 10px;
  color: #fffdf8;
  background: rgba(255, 253, 248, 0.08);
  font: inherit;
  font-size: 11px;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.guide-trigger:hover {
  border-color: #bad1e8;
  background: rgba(186, 209, 232, 0.16);
}

.guide-trigger:focus-visible,
.guide-dialog button:focus-visible {
  outline: 2px solid #bad1e8;
  outline-offset: 2px;
}

.guide-backdrop {
  --panel: #fffdf8;
  --panel-soft: #f6f1e6;
  --line: #d7c9ae;
  --glow: #b9955d;
  position: fixed;
  z-index: 3000;
  inset: 0;
  display: grid;
  align-items: end;
  justify-items: center;
  padding: 20px;
  color: #272b32;
  pointer-events: none;
}

.guide-shield {
  position: fixed;
  inset: 0;
  pointer-events: auto;
}

.guide-dim {
  position: fixed;
  inset: 0;
  background: rgba(20, 31, 42, 0.68);
}

.guide-spotlight {
  position: fixed;
  z-index: 1;
  border-radius: 9px;
  box-shadow: 0 0 0 9999px rgba(20, 31, 42, 0.68), 0 0 0 3px var(--glow);
  opacity: 0;
  pointer-events: none;
}

.guide-spotlight.active {
  opacity: 1;
}

.guide-spotlight.moving {
  transition: left 0.4s cubic-bezier(0.22, 1, 0.36, 1),
    top 0.4s cubic-bezier(0.22, 1, 0.36, 1),
    width 0.4s cubic-bezier(0.22, 1, 0.36, 1),
    height 0.4s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.2s ease;
}

.guide-dialog {
  position: relative;
  z-index: 1;
  width: min(100%, 430px);
  max-height: calc(100dvh - 40px);
  overflow-y: auto;
  padding: 22px;
  border: 1px solid var(--glow);
  border-radius: 16px;
  color: inherit;
  background: var(--panel);
  box-shadow: 0 18px 54px rgba(13, 24, 35, 0.34);
  pointer-events: auto;
}

.guide-progress {
  margin: 0 0 8px;
  color: #96713b;
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.08em;
}

.guide-dialog h2 {
  margin: 0 0 8px;
  color: #354d65;
  font-size: 18px;
}

.guide-dialog #guide-description {
  margin: 0;
  color: #626b71;
  font-size: 12px;
  line-height: 1.8;
}

.guide-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 18px;
}

.guide-actions button {
  min-height: 38px;
  padding: 7px 12px;
  border: 1px solid var(--line);
  border-radius: 9px;
  color: #354d65;
  background: var(--panel-soft);
  font: inherit;
  font-size: 11px;
  cursor: pointer;
}

.guide-actions .guide-next {
  border-color: #354d65;
  color: #fffdf8;
  background: #354d65;
  font-weight: 700;
}

@media (max-width: 520px) {
  .guide-backdrop {
    align-items: start;
    padding: max(12px, env(safe-area-inset-top)) 12px 12px;
  }

  .guide-dialog {
    max-height: calc(100dvh - 24px);
  }
}

@media (prefers-reduced-motion: reduce) {
  .guide-spotlight.moving {
    transition: none;
  }
}
</style>
