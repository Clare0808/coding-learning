<template>
  <div class="app-shell">
    <aside class="sidebar">
      <router-link class="brand" to="/" aria-label="學習拾光首頁">
        <span class="brand-mark" aria-hidden="true">拾</span>
        <span class="brand-copy">
          <strong>學習拾光</strong>
          <small>LEARN AT YOUR OWN PACE</small>
        </span>
      </router-link>

      <p class="nav-label">學習空間</p>
      <nav class="sidebar-nav" aria-label="主要導覽">
        <router-link class="nav-item" to="/" exact-active-class="active">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="4" y="4" width="6" height="6" rx="1.5" />
            <rect x="14" y="4" width="6" height="6" rx="1.5" />
            <rect x="4" y="14" width="6" height="6" rx="1.5" />
            <rect x="14" y="14" width="6" height="6" rx="1.5" />
          </svg>
          <span>學習總覽</span>
        </router-link>
        <router-link class="nav-item" to="/plan" exact-active-class="active">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M8 5h12M8 12h12M8 19h12" />
            <path d="m3.5 5 .8.8L6 4m-2.5 8 .8.8L6 11m-2.5 8 .8.8L6 18" />
          </svg>
          <span>建立學習計畫</span>
        </router-link>
        <router-link
          class="nav-item"
          to="/learning-map"
          exact-active-class="active"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <circle cx="5" cy="6" r="2" />
            <circle cx="19" cy="18" r="2" />
            <circle cx="18" cy="6" r="2" />
            <path d="M7 6h7a4 4 0 0 1 4 4v6M5 8v8a2 2 0 0 0 2 2h10" />
          </svg>
          <span>學習地圖</span>
        </router-link>
      </nav>
    </aside>

    <div class="app-content">
      <router-view />
    </div>
  </div>
</template>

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
  padding: 24px;
}

.app-shell {
  display: grid;
  grid-template-columns: 232px minmax(0, 1fr);
  width: 100%;
  max-width: 1540px;
  height: calc(100vh - 48px);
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
  border-right: 1px solid #e5dfd4;
  background: #f1eee5;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 1px 9px 31px;
  color: #272b32;
  text-decoration: none;
}

.brand-mark {
  display: grid;
  width: 38px;
  height: 38px;
  flex: 0 0 38px;
  place-items: center;
  border-radius: 13px;
  color: #fffdf8;
  background: #526a84;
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
  color: #a0a49f;
  font-size: 8px;
  letter-spacing: 0.13em;
  white-space: nowrap;
}

.nav-label {
  margin: 0 0 9px;
  padding: 0 12px;
  color: #a1a59f;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.11em;
}

.sidebar-nav {
  display: grid;
  gap: 5px;
}

.nav-item {
  display: flex;
  min-height: 44px;
  align-items: center;
  gap: 12px;
  padding: 0 12px;
  border-radius: 12px;
  color: #69716b;
  font-size: 13px;
  font-weight: 550;
  text-decoration: none;
  transition: color 0.18s ease, background 0.18s ease;
}

.nav-item:hover {
  color: #354d65;
  background: #e9edf1;
}

.nav-item.active {
  color: #354d65;
  background: #e9edf1;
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
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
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

  .nav-item {
    min-height: 38px;
    gap: 7px;
    padding: 0 9px;
    font-size: 11px;
    white-space: nowrap;
  }

  .nav-item svg {
    width: 16px;
    height: 16px;
    flex-basis: 16px;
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
    gap: 5px;
    padding: 0 7px;
    font-size: 10px;
  }
}
</style>
