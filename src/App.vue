<template>
  <div class="app-shell">
    <aside
      class="sidebar"
      :class="{ 'sidebar-mobile-authenticated': isAuthenticated }"
    >
      <router-link class="brand" to="/" aria-label="ZeraCode 首頁">
        <span class="brand-logo-frame" aria-hidden="true">
          <img class="brand-logo" :src="brandLogoLight" alt="" />
        </span>
      </router-link>

      <section
        v-if="isAuthenticated"
        class="sidebar-user-mobile"
        aria-label="目前登入的使用者"
      >
        <img v-if="authUser?.picture" :src="authUser.picture" alt="" />
        <span v-else class="sidebar-user-mobile-fallback" aria-hidden="true">
          <i class="fa-solid fa-user"></i>
        </span>
        <small>{{ authUser?.email || authUser?.name || "已登入" }}</small>
        <button
          class="sidebar-user-logout"
          type="button"
          aria-label="登出"
          title="登出"
          @click="
            closeMobileMenu();
            requestLogout();
          "
        >
          <i class="fa-solid fa-right-from-bracket" aria-hidden="true"></i>
        </button>
      </section>

      <div class="sidebar-actions" @keydown.esc.stop="closeMobileMenu">
        <button
          v-if="isAuthenticated"
          class="mobile-menu-trigger"
          type="button"
          data-guide="mobile-menu-trigger"
          :aria-label="mobileMenuOpen ? '關閉功能選單' : '開啟功能選單'"
          :title="mobileMenuOpen ? '關閉功能選單' : '開啟功能選單'"
          aria-controls="mobile-function-menu"
          :aria-expanded="mobileMenuOpen"
          @click="toggleMobileMenu"
        >
          <i
            :class="mobileMenuOpen ? 'fa-solid fa-xmark' : 'fa-solid fa-bars'"
            aria-hidden="true"
          ></i>
        </button>
        <div
          id="mobile-function-menu"
          class="mobile-menu-panel"
          :class="{ 'mobile-menu-panel-open': mobileMenuOpen }"
          role="group"
          aria-label="行動功能選單"
        >
          <nav class="sidebar-nav" aria-label="主要導覽">
            <router-link
              v-if="isAuthenticated"
              id="sidebar-home"
              data-guide="home-link"
              class="nav-item"
              to="/"
              exact-active-class="active"
              aria-label="首頁"
              title="首頁"
              @click="closeMobileMenu"
            >
              <i class="fa-solid fa-house"></i>
              <span>首頁</span>
            </router-link>
            <router-link
              v-if="isAuthenticated"
              id="sidebar-plan"
              data-guide="plan-link"
              class="nav-item"
              to="/plan"
              exact-active-class="active"
              aria-label="學習計劃"
              title="學習計劃"
              @click="closeMobileMenu"
            >
              <i class="fa-solid fa-bars-staggered"></i>
              <span>學習計畫</span>
            </router-link>
            <router-link
              v-if="isAuthenticated"
              id="sidebar-learning-map"
              data-guide="learning-map-link"
              class="nav-item"
              to="/learning-map"
              exact-active-class="active"
              aria-label="學習地圖"
              title="學習地圖"
              @click="closeMobileMenu"
            >
              <i class="fa-regular fa-map"></i>
              <span>學習地圖</span>
            </router-link>
            <router-link
              v-if="isAuthenticated"
              id="sidebar-achievements"
              data-guide="achievements-link"
              class="nav-item"
              to="/achievements"
              exact-active-class="active"
              aria-label="成就系統"
              title="成就系統"
              @click="closeMobileMenu"
            >
              <i class="fa-solid fa-trophy"></i>
              <span>成就系統</span>
            </router-link>
          </nav>

          <FeatureGuide
            v-if="isAuthenticated"
            :is-authenticated="isAuthenticated"
            @open="closeMobileMenu"
          />
        </div>
      </div>

      <div class="sidebar-footer">
        <section v-if="!isAuthenticated" class="sidebar-auth">
          <div
            id="sidebar-auth"
            ref="googleButton"
            data-guide="sign-in"
            class="sidebar-google-button"
          ></div>
          <small v-if="authError" role="alert">{{ authError }}</small>
          <small v-else-if="setupMessage">{{ setupMessage }}</small>
        </section>
        <section v-else class="sidebar-user">
          <img v-if="authUser?.picture" :src="authUser.picture" alt="" />
          <div class="sidebar-user-copy">
            <strong>{{ authUser?.name || "已登入" }}</strong>
            <small>{{ authUser?.email }}</small>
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
import FeatureGuide from "@/components/FeatureGuide.vue";
import brandLogoLight from "@/assets/brandlogoLight.png";
import { apiService } from "@/service/api";

const GOOGLE_IDENTITY_SCRIPT = "https://accounts.google.com/gsi/client";

export default {
  name: "App",
  components: { ConfirmDialog, FeatureGuide },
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
    const mobileMenuOpen = ref(false);
    const logoutConfirmVisible = ref(false);
    const isSigningOut = ref(false);
    let dismissTimer = null;
    let googleClientId = "";
    let googleIdentityInitialized = false;
    let renderedGoogleButton = null;
    let renderedGoogleWidth = 0;
    let googleScriptPromise = null;
    let googleButtonObserver = null;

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

    const toggleMobileMenu = () => {
      mobileMenuOpen.value = !mobileMenuOpen.value;
    };

    const closeMobileMenu = () => {
      mobileMenuOpen.value = false;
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
          message: "你已安全登出 ZeraCode。",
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

      const availableWidth = Math.floor(
        googleButton.value.getBoundingClientRect().width
      );
      const buttonWidth = Math.max(120, Math.min(200, availableWidth));
      if (
        renderedGoogleButton === googleButton.value &&
        renderedGoogleWidth === buttonWidth
      )
        return;
      googleButton.value.replaceChildren();
      googleIdentity.renderButton(googleButton.value, {
        theme: "outline",
        size: "large",
        shape: "pill",
        text: "signin_with",
        locale: "zh-TW",
        width: buttonWidth,
      });
      renderedGoogleButton = googleButton.value;
      renderedGoogleWidth = buttonWidth;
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

    const observeGoogleButton = () => {
      if (typeof ResizeObserver !== "undefined") {
        googleButtonObserver?.disconnect();
        googleButtonObserver = new ResizeObserver(() => {
          if (!isAuthenticated.value && googleClientId) {
            initializeGoogleIdentity(googleClientId);
          }
        });
        if (googleButton.value)
          googleButtonObserver.observe(googleButton.value);
      }
    };

    onMounted(() => {
      observeGoogleButton();
      ensureGoogleButton();
    });

    watch(isAuthenticated, async (authenticated) => {
      if (!authenticated) closeMobileMenu();
      renderedGoogleButton = null;
      renderedGoogleWidth = 0;
      if (authenticated) {
        window.google?.accounts?.id?.cancel();
        return;
      }
      setupMessage.value = "";
      await nextTick();
      observeGoogleButton();
      await ensureGoogleButton();
    });

    onBeforeUnmount(() => {
      if (dismissTimer) clearTimeout(dismissTimer);
      googleButtonObserver?.disconnect();
    });

    return {
      isAuthenticated,
      authUser,
      authError,
      brandLogoLight,
      toastNotice,
      dismissToast,
      googleButton,
      setupMessage,
      mobileMenuOpen,
      toggleMobileMenu,
      closeMobileMenu,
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
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 27px 17px 22px;
  border: 1px solid #e5dfd4;
  color: #fffdf8;
  background: #354d65;
}

.brand {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1px 9px 31px;
  color: #fffdf8;
  text-decoration: none;
}

.brand-logo-frame {
  display: block;
  width: 132px;
  flex: 0 0 auto;
}

.brand-logo {
  display: block;
  width: 100%;
  height: auto;
}

.brand-copy {
  display: none;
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

.sidebar-actions {
  display: flex;
  min-height: 0;
  flex: 1 1 auto;
  flex-direction: column;
}

.mobile-menu-trigger {
  display: none;
}

.mobile-menu-panel {
  display: contents;
}

.sidebar .mobile-menu-panel > .guide-trigger {
  position: absolute;
  top: 29px;
  right: 18px;
  z-index: 1;
  display: grid;
  width: 36px;
  min-height: 36px;
  place-items: center;
  margin: 0;
  padding: 0;
  border: 0;
  border-radius: 10px;
  color: #fffdf8;
  background: transparent;
  font-size: 0;
}

.sidebar .mobile-menu-panel > .guide-trigger:hover {
  color: #354d65;
  background: #bad1e8;
}

.sidebar .mobile-menu-panel > .guide-trigger i {
  font-size: 16px;
}

.sidebar .mobile-menu-panel > .guide-trigger span {
  display: none;
}

.sidebar-footer {
  padding-top: 22px;
}

.sidebar-auth,
.sidebar-user {
  min-width: 0;
  padding-bottom: 10px;
  border-radius: 14px;
}

.sidebar-google-button {
  display: flex;
  width: 100%;
  min-width: 0;
  min-height: 40px;
  justify-content: center;
  overflow: hidden;
}

.sidebar-google-button iframe {
  max-width: 100%;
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

.sidebar-user-mobile,
.sidebar-user-logout {
  display: none;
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
    position: relative;
    display: flex;
    height: 60px;
    min-height: 60px;
    max-height: 60px;
    flex: 0 0 60px;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    flex-wrap: nowrap;
    gap: 6px;
    overflow: visible;
    padding: 0 16px;
    border-right: 0;
    border-bottom: 1px solid #e5dfd4;
  }

  .brand {
    flex: 0 0 auto;
    flex-direction: row;
    align-items: center;
    gap: 8px;
    padding: 0;
  }

  .brand-logo-frame {
    position: relative;
    width: 38px;
    height: 38px;
    flex-basis: 38px;
    overflow: hidden;
  }

  .brand-logo {
    position: absolute;
    top: 0;
    left: 50%;
    width: 60px;
    max-width: none;
    transform: translateX(-50%);
  }

  .brand-copy {
    display: flex;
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
    flex: 0 0 auto;
    align-items: center;
    gap: 5px;
  }

  .sidebar-actions {
    display: flex;
    min-width: 0;
    flex: 0 0 auto;
    flex-direction: row;
    align-items: center;
    gap: 5px;
  }

  .sidebar.sidebar-mobile-authenticated .sidebar-actions {
    position: fixed;
    z-index: 1200;
    left: 14px;
    bottom: calc(16px + env(safe-area-inset-bottom));
    display: block;
    width: 52px;
    height: 52px;
    min-width: 52px;
    flex: 0 0 52px;
    margin: 0;
    padding: 0;
    overflow: visible;
  }

  .mobile-menu-trigger {
    position: relative;
    z-index: 2;
    display: grid;
    width: 52px;
    height: 52px;
    place-items: center;
    border: 0;
    border-radius: 50%;
    color: #fffdf8;
    background: #354d65;
    box-shadow: 0 8px 22px rgba(38, 59, 80, 0.24);
    font-size: 19px;
    cursor: pointer;
    transition: all 0.3s ease;
  }

  .mobile-menu-trigger:hover {
    transform: translateY(-2px);
    color: #272b32;
    background: #bad1e8;
  }

  .mobile-menu-trigger:focus-visible {
    outline: 3px solid rgba(82, 106, 132, 0.4);
    outline-offset: 3px;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel {
    position: absolute;
    bottom: calc(100% + 10px);
    left: 0;
    display: grid;
    width: min(320px, calc(100vw - 28px));
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 6px;
    padding: 10px;
    border: 1px solid #e5dfd4;
    border-radius: 16px;
    background: #fffdf8;
    box-shadow: 0 14px 36px rgba(20, 31, 42, 0.24);
    clip-path: inset(100% 0 0 round 16px);
    opacity: 0;
    pointer-events: none;
    visibility: hidden;
    transition: clip-path 0.26s cubic-bezier(0.22, 1, 0.36, 1),
      opacity 0.18s ease, visibility 0s linear 0.26s;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel.mobile-menu-panel-open {
    clip-path: inset(0 round 16px);
    opacity: 1;
    pointer-events: auto;
    visibility: visible;
    transition: clip-path 0.26s cubic-bezier(0.22, 1, 0.36, 1),
      opacity 0.18s ease, visibility 0s;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel .sidebar-nav {
    display: contents;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel .nav-item,
  .sidebar-mobile-authenticated .mobile-menu-panel > .guide-trigger {
    display: flex;
    width: 100%;
    min-height: 42px;
    align-items: center;
    justify-content: flex-start;
    gap: 9px;
    margin: 0;
    padding: 0 10px;
    border: 0;
    border-radius: 11px;
    color: #354d65;
    background: transparent;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    text-align: left;
    white-space: nowrap;
    cursor: pointer;
    transition: background 0.2s ease, color 0.2s ease;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel > .guide-trigger {
    position: static;
    top: auto;
    right: auto;
    z-index: auto;
    grid-column: 1 / -1;
    grid-row: auto;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel-open .nav-item,
  .sidebar-mobile-authenticated .mobile-menu-panel-open > .guide-trigger {
    animation: mobile-menu-item-in 0.18s ease both;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel-open .nav-item:nth-child(2),
  .sidebar-mobile-authenticated .mobile-menu-panel-open .nav-item:nth-child(4),
  .sidebar-mobile-authenticated .mobile-menu-panel-open > .guide-trigger {
    animation-delay: 0.05s;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel-open .nav-item:nth-child(3),
  .sidebar-mobile-authenticated .mobile-menu-panel-open > .guide-trigger {
    animation-delay: 0.1s;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel .nav-item:hover,
  .sidebar-mobile-authenticated .mobile-menu-panel > .guide-trigger:hover {
    color: #354d65;
    background: #e8f0f7;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel .nav-item.active {
    color: #272b32;
    background: #bad1e8;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel .nav-item i,
  .sidebar-mobile-authenticated .mobile-menu-panel > .guide-trigger i {
    width: 18px;
    flex: 0 0 18px;
    font-size: 15px;
    text-align: center;
  }

  .sidebar-mobile-authenticated .mobile-menu-panel > .guide-trigger span {
    display: inline;
  }

  .sidebar-user-mobile {
    display: flex;
    min-width: 0;
    flex: 0 1 65%;
    max-width: 65%;
    align-items: center;
    gap: 6px;
    overflow: hidden;
  }

  .sidebar-user-mobile img,
  .sidebar-user-mobile-fallback {
    display: grid;
    width: 27px;
    height: 27px;
    flex: 0 0 27px;
    place-items: center;
    overflow: hidden;
    border-radius: 50%;
    color: #354d65;
    background: #bad1e8;
    font-size: 12px;
  }

  .sidebar-user-mobile img {
    object-fit: cover;
  }

  .sidebar-user-mobile small {
    flex: 1 1 auto;
    min-width: 0;
    overflow: hidden;
    color: #fffdf8;
    font-size: 9px;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .sidebar-user-logout {
    display: grid;
    width: 30px;
    height: 30px;
    flex: 0 0 30px;
    place-items: center;
    margin-left: 2px;
    border: 0;
    border-radius: 10px;
    color: #fffdf8;
    background: transparent;
    font-size: 15px;
    cursor: pointer;
    transition: color 0.2s ease, background 0.2s ease;
  }

  .sidebar-user-logout:hover {
    color: #354d65;
    background: #bad1e8;
  }

  .sidebar-user-logout:focus-visible {
    outline: 2px solid #bad1e8;
    outline-offset: 2px;
  }

  .sidebar-footer {
    display: contents;
  }

  .sidebar-auth {
    flex: 0 1 200px;
    min-width: 120px;
    padding: 0;
  }

  .sidebar-user {
    display: none;
  }

  .sidebar-mobile-authenticated
    .mobile-menu-panel
    > .guide-trigger:focus-visible {
    outline: 2px solid #526a84;
    outline-offset: 2px;
  }

  .sidebar-google-button {
    max-width: 100%;
  }

  .sidebar-auth small {
    margin: 5px 0 0;
  }

  .sidebar-user {
    display: none;
  }

  .nav-item {
    width: 36px;
    min-height: 38px;
    justify-self: center;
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

  .nav-item i {
    font-size: 16px;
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
    gap: 4px;
    padding: 0 20px;
  }

  .brand-copy strong {
    font-size: 11px;
  }

  .brand {
    gap: 5px;
  }

  .brand-logo-frame {
    width: 30px;
    height: 30px;
    flex-basis: 30px;
  }

  .brand-logo {
    width: 45px;
  }

  .sidebar-user-mobile {
    flex-basis: 65%;
    min-width: 0;
    gap: 4px;
  }

  .sidebar-user-mobile img,
  .sidebar-user-mobile-fallback {
    width: 23px;
    height: 23px;
    flex-basis: 23px;
    font-size: 10px;
  }

  .sidebar-user-mobile small {
    font-size: 8px;
  }

  .sidebar-user-logout {
    width: 28px;
    height: 28px;
    flex-basis: 28px;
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

  .mobile-menu-panel,
  .mobile-menu-panel-open,
  .mobile-menu-panel-open .nav-item,
  .mobile-menu-panel-open > .guide-trigger {
    animation: none !important;
    clip-path: none !important;
    transition: none !important;
  }
}

@keyframes mobile-menu-item-in {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}
</style>
