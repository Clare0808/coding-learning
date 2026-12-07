<template>
  <Teleport to="body">
    <Transition name="confirm-dialog">
      <div v-if="visible" class="confirm-overlay" @click.self="cancel">
        <section
          ref="dialogElement"
          class="confirm-card"
          :class="{ danger }"
          role="alertdialog"
          aria-modal="true"
          aria-labelledby="confirm-dialog-title"
          aria-describedby="confirm-dialog-message"
          tabindex="-1"
          @keydown.esc.prevent="cancel"
        >
          <span class="confirm-icon" aria-hidden="true">
            <i
              :class="
                danger ? 'fa-solid fa-trash-can' : 'fa-solid fa-circle-question'
              "
            ></i>
          </span>
          <h2 id="confirm-dialog-title">{{ title }}</h2>
          <div class="confirm-actions">
            <button
              ref="cancelButton"
              class="confirm-cancel"
              type="button"
              :disabled="loading"
              @click="cancel"
            >
              {{ cancelText }}
            </button>
            <button
              class="confirm-submit"
              :class="{ danger }"
              type="button"
              :disabled="loading"
              @click="$emit('confirm')"
            >
              {{ loading ? loadingText : confirmText }}
            </button>
          </div>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { nextTick, onBeforeUnmount, ref, watch } from "vue";

export default {
  name: "ConfirmDialog",
  props: {
    visible: { type: Boolean, default: false },
    title: { type: String, required: true },
    message: { type: String, required: true },
    confirmText: { type: String, default: "確定" },
    cancelText: { type: String, default: "取消" },
    loadingText: { type: String, default: "處理中…" },
    danger: { type: Boolean, default: false },
    loading: { type: Boolean, default: false },
  },
  emits: ["confirm", "cancel"],
  setup(props, { emit }) {
    const dialogElement = ref(null);
    const cancelButton = ref(null);
    const cancel = () => {
      if (!props.loading) emit("cancel");
    };

    watch(
      () => props.visible,
      async (visible) => {
        if (!visible) return;
        await nextTick();
        cancelButton.value?.focus();
      }
    );

    onBeforeUnmount(() => {
      dialogElement.value?.blur();
    });

    return { dialogElement, cancelButton, cancel };
  },
};
</script>

<style lang="scss" scoped>
.confirm-overlay {
  position: fixed;
  z-index: 3000;
  inset: 0;
  display: grid;
  place-items: center;
  padding: 20px;
  background: rgba(17, 30, 44, 0.58);
  backdrop-filter: blur(4px);
}

.confirm-card {
  width: min(420px, 100%);
  padding: 27px 28px 22px;
  border: 1px solid #e5dfd4;
  border-radius: 20px;
  outline: none;
  color: #272b32;
  background: #fffdf8;
  box-shadow: 0 28px 80px rgba(5, 13, 26, 0.32);
  text-align: center;
}

.confirm-icon {
  display: grid;
  width: 48px;
  height: 48px;
  place-items: center;
  margin: 0 auto;
  border-radius: 15px;
  color: #526a84;
  background: #e8edf1;
  font-size: 19px;
}

.confirm-card.danger .confirm-icon {
  color: #995c52;
  background: #f7e9e5;
}

.confirm-card h2 {
  margin: 15px 0 0;
  color: #354d65;
  font-size: 17px;
}

.confirm-card p {
  margin: 8px 0 0;
  color: #737b83;
  font-size: 11px;
  line-height: 1.75;
  white-space: pre-line;
}

.confirm-actions {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 23px;
}

.confirm-actions button {
  min-width: 104px;
  min-height: 40px;
  padding: 0 15px;
  border: 0;
  border-radius: 10px;
  font: inherit;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
}

.confirm-cancel {
  color: #526a84;
  background: #edf1f3;
}

.confirm-cancel:hover:not(:disabled) {
  background: #dfe6ec;
}

.confirm-submit {
  color: #fffdf8;
  background: #354d65;
}

.confirm-submit:hover:not(:disabled) {
  background: #263b50;
}

.confirm-submit.danger {
  background: #995c52;
}

.confirm-submit.danger:hover:not(:disabled) {
  background: #80483f;
}

.confirm-actions button:disabled {
  cursor: wait;
  opacity: 0.6;
}

.confirm-dialog-enter-active,
.confirm-dialog-leave-active {
  transition: opacity 0.2s ease;
}

.confirm-dialog-enter-active .confirm-card,
.confirm-dialog-leave-active .confirm-card {
  transition: transform 0.24s cubic-bezier(0.2, 0.8, 0.2, 1), opacity 0.2s ease;
}

.confirm-dialog-enter-from,
.confirm-dialog-leave-to {
  opacity: 0;
}

.confirm-dialog-enter-from .confirm-card,
.confirm-dialog-leave-to .confirm-card {
  transform: translateY(10px) scale(0.96);
  opacity: 0;
}
</style>
