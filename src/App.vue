<template>
  <div class="app-shell">
    <aside class="sidebar">
      <router-link class="brand" to="/" aria-label="學習拾光首頁">
        <span class="brand-mark" aria-hidden="true">
          <i class="fa-solid fa-book-open"></i>
        </span>
        <span class="brand-copy">
          <strong>學習拾光</strong>
        </span>
      </router-link>

      <nav class="sidebar-nav" aria-label="主要導覽">
        <router-link
          class="nav-item"
          to="/"
          exact-active-class="active"
          aria-label="首頁"
          title="首頁"
        >
          <i class="fa-solid fa-house"></i>
          <span>首頁</span>
        </router-link>
        <router-link
          v-if="isAuthenticated"
          class="nav-item"
          to="/plan"
          exact-active-class="active"
          aria-label="學習計劃"
          title="學習計劃"
        >
          <i class="fa-solid fa-bars-staggered"></i>
          <span>學習計畫</span>
        </router-link>
        <router-link
          v-if="isAuthenticated"
          class="nav-item"
          to="/learning-map"
          exact-active-class="active"
          aria-label="學習地圖"
          title="學習地圖"
        >
          <i class="fa-regular fa-map"></i>
          <span>學習地圖</span>
        </router-link>
        <router-link
          v-if="isAuthenticated"
          class="nav-item"
          to="/achievements"
          exact-active-class="active"
          aria-label="成就系統"
          title="成就系統"
        >
          <i class="fa-solid fa-trophy"></i>
          <span>成就系統</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <section v-if="!isAuthenticated" class="sidebar-auth">
          <div ref="googleButton" class="sidebar-google-button"></div>
          <small v-if="authError" role="alert">{{ authError }}</small>
          <small v-else-if="setupMessage">{{ setupMessage }}</small>
        </section>
        <section v-else class="sidebar-user">
          <img v-if="authUser.picture" :src="authUser.picture" alt="" />
          <div class="sidebar-user-copy">
            <strong>{{ authUser.name || "已登入" }}</strong>
            <small>{{ authUser.email }}</small>
          </div>
          <button
            type="button"
            aria-label="登出"
            title="登出"
            @click="requestLogout"
          >
            <i class="fa-solid fa-right-from-bracket"></i>
          </button>
        </section>
      </div>
    </aside>

    <div class="app-content">
      <router-view v-slot="{ Component, route }">
        <Transition name="view" mode="out-in" appear>
          <component :is="Component" :key="route.path" />
        </Transition>
      </router-view>
    </div>

    <Transition name="toast-slide">
      <aside
        v-if="toastNotice"
        class="app-toast"
        :class="`app-toast-${toastNotice.type}`"
        role="status"
        aria-live="polite"
      >
        <span class="toast-icon" aria-hidden="true">
          <i class="fa-solid fa-circle-check"></i>
        </span>
        <div class="toast-copy">
          <strong>{{ toastNotice.title }}</strong>
          <span>{{ toastNotice.message }}</span>
        </div>
        <button
          class="toast-close"
          type="button"
          aria-label="關閉通知"
          @click="dismissToast"
        >
          ×
        </button>
      </aside>
    </Transition>

    <ConfirmDialog
      :visible="logoutConfirmVisible"
      title="確定要登出嗎？"
      message="登出後會返回首頁，個人學習資料會在下次登入時重新載入。"
      confirm-text="登出"
      cancel-text="繼續使用"
      :loading="isSigningOut"
      loading-text="登出中…"
      @cancel="logoutConfirmVisible = false"
      @confirm="confirmLogout"
    />
  </div>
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
import { useStore } from "vuex";

import ConfirmDialog from "@/components/ConfirmDialog.vue";
import { apiService } from "@/service/api";

const GOOGLE_IDENTITY_SCRIPT = "https://accounts.google.com/gsi/client";

export default {
  name: "App",
  components: { ConfirmDialog },
  setup() {
    const store = useStore();
    const route = useRoute();
    const router = useRouter();
    const isAuthenticated = computed(() => store.getters.isAuthenticated);
    const authUser = computed(() => store.state.auth.user);
    const authError = computed(() => store.state.auth.error);
    const toastNotice = computed(() => store.state.toastNotice);
    const googleButton = ref(null);
    const setupMessage = ref("");
    const logoutConfirmVisible = ref(false);
    const isSigningOut = ref(false);
    let dismissTimer = null;
    let googleClientId = "";
    let googleIdentityInitialized = false;
    let renderedGoogleButton = null;
    let googleScriptPromise = null;

    const dismissToast = () => {
      if (dismissTimer) clearTimeout(dismissTimer);
      store.commit("clearToast");
    };

    watch(toastNotice, (notice) => {
      if (dismissTimer) clearTimeout(dismissTimer);
      if (notice) {
        dismissTimer = setTimeout(dismissToast, 3600);
      }
    });

    const requestLogout = () => {
      logoutConfirmVisible.value = true;
    };

    const confirmLogout = async () => {
      if (isSigningOut.value) return;
      isSigningOut.value = true;
      try {
        await store.dispatch("logout");
        logoutConfirmVisible.value = false;
        await router.replace({ name: "HomePage" });
        store.commit("showToast", {
          title: "已登出",
          message: "你已安全登出學習拾光。",
        });
      } finally {
        isSigningOut.value = false;
      }
    };

    const initializeGoogleIdentity = (clientId) => {
      const googleIdentity = window.google?.accounts?.id;
      if (!googleIdentity || !googleButton.value) return;

      if (!googleIdentityInitialized) {
        googleIdentity.initialize({
          client_id: clientId,
          callback: async (response) => {
            try {
              await store.dispatch("signInWithGoogle", response.credential);
              const redirect = route.query.redirect;
              if (
                typeof redirect === "string" &&
                redirect.startsWith("/") &&
                !redirect.startsWith("//")
              ) {
                await router.replace(redirect);
              }
            } catch (_error) {
              // The authentication error is displayed from Vuex state below.
            }
          },
        });
        googleIdentityInitialized = true;
      }

      if (renderedGoogleButton === googleButton.value) return;
      googleIdentity.renderButton(googleButton.value, {
        theme: "outline",
        size: "large",
        shape: "pill",
        text: "signin_with",
        locale: "zh-TW",
        width: 200,
      });
      renderedGoogleButton = googleButton.value;
    };

    const loadGoogleIdentityScript = () => {
      if (window.google?.accounts?.id) return Promise.resolve();
      if (googleScriptPromise) return googleScriptPromise;

      googleScriptPromise = new Promise((resolve, reject) => {
        let script = document.querySelector(
          `script[src="${GOOGLE_IDENTITY_SCRIPT}"]`
        );
        if (!script) {
          script = document.createElement("script");
          script.src = GOOGLE_IDENTITY_SCRIPT;
          script.async = true;
          script.defer = true;
        }
        script.addEventListener("load", resolve, { once: true });
        script.addEventListener(
          "error",
          () => reject(new Error("無法載入 Google 登入服務，請檢查網路。")),
          { once: true }
        );
        if (!script.isConnected) document.head.appendChild(script);
      }).catch((error) => {
        googleScriptPromise = null;
        throw error;
      });

      return googleScriptPromise;
    };

    const ensureGoogleButton = async () => {
      if (isAuthenticated.value) return;
      try {
        const config = await apiService.get("/config");
        if (!config.googleClientId) {
          setupMessage.value = "請設定後端 GOOGLE_CLIENT_ID。";
          return;
        }
        googleClientId = config.googleClientId;
        await loadGoogleIdentityScript();
        await nextTick();
        if (!isAuthenticated.value) {
          initializeGoogleIdentity(googleClientId);
        }
      } catch (error) {
        setupMessage.value =
          error.message || "無法讀取登入設定，請確認後端服務已啟動。";
      }
    };

    onMounted(ensureGoogleButton);

    watch(isAuthenticated, async (authenticated) => {
      renderedGoogleButton = null;
      if (authenticated) {
        window.google?.accounts?.id?.cancel();
        return;
      }
      setupMessage.value = "";
      await nextTick();
      await ensureGoogleButton();
    });

    onBeforeUnmount(() => {
      if (dismissTimer) clearTimeout(dismissTimer);
    });

    return {
      isAuthenticated,
      authUser,
      authError,
      toastNotice,
      dismissToast,
      googleButton,
      setupMessage,
      logoutConfirmVisible,
      isSigningOut,
      requestLogout,
      confirmLogout,
    };
  },
};
</script>

<style lang="scss">
:root {
  color-scheme: light;
  font-family: "Noto Serif TC", "PMingLiU", "MingLiU", serif;
  line-height: 1.75;
  font-synthesis: none;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

* {
  box-sizing: border-box;
}

body {
  height: 100vh;
  min-width: 320px;
  overflow: hidden;
  margin: 0;
  color: #272b32;
  background: #192638;
}

#app {
  height: 100vh;
  padding: 10px;
}

.app-shell {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
  width: 100%;
  max-width: 1540px;
  height: calc(100vh - 20px);
  min-height: 0;
  margin: 0 auto;
  overflow: hidden;
  border-radius: 23px;
  background: #f8f5ec;
  box-shadow: 0 26px 90px rgba(5, 13, 26, 0.38);
}

.sidebar {
  display: flex;
  flex-direction: column;
  padding: 27px 17px 22px;
  border: 1px solid #e5dfd4;
  color: #fffdf8;
  background: #354d65;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 1px 9px 31px;
  color: #fffdf8;
  text-decoration: none;
}

.brand-mark {
  display: grid;
  width: 38px;
  height: 38px;
  flex: 0 0 38px;
  place-items: center;
  border-radius: 13px;
  color: #354d65;
  background: #bad1e8;
  box-shadow: 0 5px 12px rgba(82, 106, 132, 0.2);
  font-size: 17px;
  font-weight: 700;
}

.brand-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 3px;
}

.brand-copy strong {
  font-size: 15px;
  letter-spacing: 0.02em;
}

.brand-copy small {
  color: #fffdf8;
  font-size: 8px;
  letter-spacing: 0.13em;
  white-space: nowrap;
}

.nav-label {
  margin: 0 0 9px;
  padding: 0 12px;
  color: #fffdf8;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.11em;
}

.sidebar-nav {
  display: grid;
  gap: 5px;
}

.sidebar-footer {
  margin-top: auto;
  padding-top: 22px;
}

.sidebar-auth,
.sidebar-user {
  padding-bottom: 10px;
  border-radius: 14px;
}

.sidebar-google-button {
  width: 200px;
  min-height: 40px;
  margin-left: -18px;
  overflow: visible;
}

.sidebar-auth small {
  display: block;
  margin-top: 7px;
  color: #fffdf8;
  font-size: 9px;
  line-height: 1.5;
  overflow-wrap: anywhere;
}

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 9px;
}

.sidebar-user img {
  width: 32px;
  height: 32px;
  flex: 0 0 32px;
  border-radius: 50%;
  object-fit: cover;
}

.sidebar-user-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
}

.sidebar-user-copy strong,
.sidebar-user-copy small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-user-copy strong {
  color: #fffdf8;
  font-size: 11px;
}

.sidebar-user-copy small {
  color: #fffdf8;
  font-size: 9px;
}

.sidebar-user button {
  width: 28px;
  height: 28px;
  flex: 0 0 28px;
  border: 0;
  border-radius: 8px;
  color: #fffdf8;
  background: transparent;
  font-size: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.sidebar-user button:hover {
  color: #bad1e8;
}

.nav-item {
  display: flex;
  min-height: 44px;
  align-items: center;
  gap: 12px;
  padding: 0 12px;
  border-radius: 12px;
  color: #fffdf8;
  font-size: 13px;
  font-weight: 550;
  text-decoration: none;
  transition: all 0.3s ease;
}

.nav-item:hover {
  color: #354d65;
  background: #bad1e8;
}

.nav-item.active {
  background: #bad1e8;
  color: #272b32;
  font-weight: 700;
}

.nav-item svg {
  width: 18px;
  height: 18px;
  flex: 0 0 18px;
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.7;
}

.app-content {
  height: 100%;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
  background: #f8f5ec;
}

.app-toast {
  position: fixed;
  z-index: 2500;
  right: 24px;
  bottom: 24px;
  display: flex;
  width: min(390px, calc(100vw - 32px));
  align-items: center;
  gap: 13px;
  padding: 13px 14px;
  border: 1px solid #d8e0e5;
  border-radius: 14px;
  color: #354d65;
  background: #fffdf8;
  box-shadow: 0 16px 44px rgba(27, 40, 53, 0.22);
}

.toast-icon {
  display: grid;
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  place-items: center;
  border-radius: 10px;
  color: #fffdf8;
  background: #63806e;
  font-size: 15px;
}

.toast-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 3px;
}

.toast-copy strong {
  font-size: 13px;
}
.toast-copy span {
  display: block;
  color: #737b83;
  font-size: 11px;
  line-height: 1.5;
}

.toast-close {
  align-self: flex-start;
  margin-left: auto;
  border: 0;
  color: #929895;
  background: transparent;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
}

.toast-slide-enter-active,
.toast-slide-leave-active {
  transition: opacity 0.28s ease, transform 0.42s cubic-bezier(0.2, 0.8, 0.2, 1);
}
.toast-slide-enter-from,
.toast-slide-leave-to {
  transform: translateX(115%) scale(0.88);
  opacity: 0;
}

.view-enter-active,
.view-leave-active {
  transition: opacity 0.42s ease, transform 0.42s ease;
}

.view-enter-from {
  transform: translateX(24px);
  opacity: 0;
}

.view-leave-to {
  transform: translateX(-18px);
  opacity: 0;
}

@media (max-width: 760px) {
  #app {
    height: 100dvh;
    padding: 0;
  }

  .app-shell {
    display: flex;
    height: 100dvh;
    min-height: 0;
    flex-direction: column;
    border-radius: 0;
  }

  .sidebar {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center;
    gap: 8px 12px;
    padding: 12px 16px;
    border-right: 0;
    border-bottom: 1px solid #e5dfd4;
  }

  .brand {
    flex: 0 0 auto;
    gap: 8px;
    padding: 0;
  }

  .brand-mark {
    width: 34px;
    height: 34px;
    flex-basis: 34px;
    border-radius: 11px;
    font-size: 15px;
  }

  .brand-copy strong {
    font-size: 13px;
  }

  .brand-copy small,
  .nav-label {
    display: none;
  }

  .sidebar-nav {
    display: flex;
    justify-content: flex-end;
    gap: 5px;
  }

  .sidebar-footer {
    grid-column: 1 / -1;
    padding-top: 0;
  }

  .sidebar-auth,
  .sidebar-user {
    padding: 7px 9px;
  }

  .sidebar-google-button {
    max-width: 100%;
    margin-left: 0;
  }

  .sidebar-auth small {
    margin: 5px 0 0;
  }

  .sidebar-user {
    display: flex;
    align-items: center;
    gap: 9px;
  }

  .nav-item {
    width: 36px;
    min-height: 38px;
    justify-content: center;
    gap: 0;
    padding: 0;
    font-size: 0;
    white-space: nowrap;
  }

  .nav-item svg {
    width: 16px;
    height: 16px;
    flex-basis: 16px;
  }

  .app-toast {
    right: 12px;
    bottom: 12px;
  }

  .app-content {
    height: auto;
    flex: 1 1 auto;
    overflow: auto;
    overscroll-behavior-y: contain;
  }
}

@media (max-width: 420px) {
  .sidebar {
    gap: 5px;
    padding-right: 10px;
    padding-left: 10px;
  }

  .brand-copy strong {
    font-size: 12px;
  }

  .nav-item {
    width: 34px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .view-enter-active,
  .view-leave-active,
  .toast-slide-enter-active,
  .toast-slide-leave-active {
    transition: none;
  }

  .view-enter-from,
  .view-leave-to,
  .toast-slide-enter-from,
  .toast-slide-leave-to {
    transform: none;
  }
}
</style>
