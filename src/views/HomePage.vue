<template>
  <main class="home-page">
    <header class="welcome-banner">
      <div>
        <p class="eyebrow"><span>✳</span> 歡迎來到學習拾光</p>
        <h1>每一小步，都讓想學的事更靠近。</h1>
        <p class="welcome-copy">從自己的節奏開始，慢慢累積學習成果。</p>
      </div>
      <div class="banner-orbit" aria-hidden="true"><span></span></div>
    </header>

    <section class="home-panels" aria-label="學習概況">
      <article class="dashboard-panel">
        <div class="panel-heading">
          <span class="panel-icon progress-icon" aria-hidden="true">◷</span>
          <div>
            <h2>目前進度</h2>
            <p>你的學習計畫進展</p>
          </div>
          <span class="status-pill">未建立</span>
        </div>
        <div class="empty-state">
          <span class="empty-symbol" aria-hidden="true">⌁</span>
          <h3>尚無學習進度</h3>
          <p>建立學習計畫後，進度會顯示在這裡。</p>
        </div>
      </article>

      <article class="dashboard-panel">
        <div class="panel-heading">
          <span class="panel-icon materials-icon" aria-hidden="true">▤</span>
          <div>
            <h2>已規劃教材</h2>
            <p>依照你的學習目標整理</p>
          </div>
          <span class="status-pill">未建立</span>
        </div>
        <div class="empty-state">
          <span class="empty-symbol" aria-hidden="true">✧</span>
          <h3>尚未規劃教材</h3>
          <p>完成學習需求問答後，教材規劃會顯示在這裡。</p>
        </div>
      </article>
    </section>
  </main>
</template>

<script>
export default {
  name: "HomePage",
};
</script>

<style lang="scss" scoped>
$ink: #272b32;
$muted: #737b83;
$line: #e5dfd4;
$paper: #fffdf8;
$canvas: #f6f1e6;
$accent: #526a84;
$accent-dark: #354d65;
$gold: #b9955d;

.home-page {
  min-height: 100%;
  padding: 30px clamp(18px, 4vw, 54px) 50px;
  color: $ink;
  background: $canvas;
  text-align: left;
}

.welcome-banner {
  position: relative;
  display: flex;
  min-height: 160px;
  align-items: flex-end;
  justify-content: space-between;
  max-width: 1250px;
  margin: 0 auto 18px;
  padding: 25px 28px;
  overflow: hidden;
  border-radius: 18px;
  color: $paper;
  background: linear-gradient(108deg, #23364b, #344c60 68%, #586c76);
}

.welcome-banner > div:first-child {
  position: relative;
  z-index: 1;
}

.eyebrow {
  margin: 0;
  color: #e7dfcf;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.eyebrow span {
  margin-right: 5px;
  color: #ead39d;
}

.welcome-banner h1 {
  margin: 12px 0 0;
  color: $paper;
  font-size: clamp(22px, 3vw, 30px);
  font-weight: 750;
  letter-spacing: -0.03em;
}

.welcome-copy {
  margin: 8px 0 0;
  color: #d4d9dc;
  font-size: 13px;
}

.banner-orbit {
  position: absolute;
  top: -76px;
  right: 8%;
  width: 175px;
  height: 175px;
  border: 1px solid rgba(255, 253, 248, 0.16);
  border-radius: 50%;
}

.banner-orbit::before {
  position: absolute;
  top: 12px;
  left: 23px;
  width: 108px;
  height: 108px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #fff3d5, #d5bd8d);
  content: "";
  opacity: 0.88;
}

.banner-orbit span {
  position: absolute;
  right: -80px;
  bottom: 8px;
  width: 120px;
  height: 55px;
  border-radius: 50%;
  background: radial-gradient(ellipse, #d98f9d 0 9%, transparent 10%);
  box-shadow: -23px -12px 0 -14px #e8b4ad, 22px 4px 0 -13px #e8b4ad;
}

.home-panels {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  max-width: 1250px;
  margin: 0 auto;
}

.dashboard-panel {
  min-height: 310px;
  padding: 21px;
  border: 1px solid $line;
  border-radius: 17px;
  background: $paper;
  box-shadow: 0 12px 34px rgba(47, 50, 53, 0.06);
}

.panel-heading {
  display: flex;
  align-items: center;
  gap: 11px;
}

.panel-heading h2 {
  margin: 0;
  font-size: 14px;
  font-weight: 750;
}

.panel-heading p {
  margin: 5px 0 0;
  color: #939992;
  font-size: 10px;
}

.panel-icon {
  display: grid;
  width: 34px;
  height: 34px;
  flex: 0 0 auto;
  place-items: center;
  border-radius: 10px;
  color: $accent;
  background: #e8edf1;
  font-size: 16px;
}

.materials-icon {
  color: #a36c70;
  background: #f4e6e3;
}

.status-pill {
  margin-left: auto;
  padding: 5px 9px;
  border-radius: 999px;
  color: #737b83;
  background: #f2efe8;
  font-size: 10px;
}

.empty-state {
  display: flex;
  min-height: 205px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  border-top: 1px solid #eee9df;
  margin-top: 20px;
  text-align: center;
}

.empty-symbol {
  display: grid;
  width: 48px;
  height: 48px;
  place-items: center;
  border-radius: 15px;
  color: $accent;
  background: #e8edf1;
  font-size: 25px;
}

.dashboard-panel:nth-child(2) .empty-symbol {
  color: $gold;
  background: #f5ecd8;
}

.empty-state h3 {
  margin: 14px 0 0;
  font-size: 14px;
  font-weight: 700;
}

.empty-state p {
  margin: 7px 0 0;
  color: $muted;
  font-size: 11px;
  line-height: 1.7;
}

@media (max-width: 700px) {
  .home-page {
    padding: 18px 14px 30px;
  }

  .welcome-banner {
    min-height: 145px;
    padding: 21px 18px;
  }

  .banner-orbit {
    right: -43px;
  }

  .home-panels {
    grid-template-columns: 1fr;
    gap: 13px;
  }

  .dashboard-panel {
    min-height: 270px;
    padding: 17px;
  }

  .empty-state {
    min-height: 170px;
  }
}

@media (max-height: 700px) and (min-width: 761px) {
  .home-page {
    padding-top: 16px;
    padding-bottom: 18px;
  }

  .welcome-banner {
    min-height: 120px;
    margin-bottom: 12px;
    padding: 18px 22px;
  }

  .home-panels {
    gap: 12px;
  }

  .dashboard-panel {
    min-height: 230px;
    padding: 16px;
  }

  .empty-state {
    min-height: 145px;
    margin-top: 13px;
  }
}
</style>
