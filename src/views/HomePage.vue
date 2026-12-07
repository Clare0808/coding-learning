<template>
  <main class="home-page">
    <header class="welcome-banner">
      <div class="welcome-content">
        <p class="eyebrow">歡迎來到學習拾光</p>
        <h1>
          {{
            authUser
              ? `歡迎回來，${authUser.name || "學習者"}`
              : "每一小步，都讓想學的事更靠近。"
          }}
        </h1>
      </div>
      <div class="banner-orbit" aria-hidden="true"><span></span></div>
    </header>

    <section class="home-panels" aria-label="個人學習資料">
      <article class="dashboard-panel">
        <div class="panel-heading">
          <span class="panel-icon progress-icon" aria-hidden="true">◷</span>
          <div>
            <h2>我的課程</h2>
          </div>
          <span class="status-pill">{{
            authUser ? `${courses.length} 門` : "未登入"
          }}</span>
        </div>

        <div v-if="!authUser || !courses.length" class="empty-state">
          <span class="empty-symbol" aria-hidden="true">⌁</span>
          <h3>{{ authUser ? "目前沒有課程資料" : "登入後查看你的課程" }}</h3>
        </div>
        <div v-else class="data-list">
          <article
            v-for="(course, index) in courses"
            :key="course._id || course.id || index"
            class="data-row"
          >
            <span class="row-marker" aria-hidden="true">{{
              String(index + 1).padStart(2, "0")
            }}</span>
            <div>
              <strong>{{
                course.title ||
                course.name ||
                course.courseName ||
                course.topic ||
                "未命名課程"
              }}</strong>
              <small>{{
                course.status ||
                course.description ||
                course.progressLabel ||
                "已同步課程資料"
              }}</small>
            </div>
          </article>
        </div>
      </article>

      <article class="dashboard-panel">
        <div class="panel-heading">
          <span class="panel-icon materials-icon" aria-hidden="true">▤</span>
          <div>
            <h2>學習記錄</h2>
          </div>
          <span class="status-pill">{{
            authUser ? `${records.length + achievements.length} 筆` : "未登入"
          }}</span>
        </div>

        <div v-if="!authUser" class="empty-state">
          <span class="empty-symbol" aria-hidden="true">✧</span>
          <h3>登入後載入個人記錄</h3>
        </div>
        <template v-else>
          <div class="record-summary">
            <div>
              <strong>{{ learningPlans.length }}</strong
              ><span>學習計畫</span>
            </div>
            <div>
              <strong>{{ achievements.length }}</strong
              ><span>教材成就</span>
            </div>
            <div>
              <strong>{{ records.length }}</strong
              ><span>其他記錄</span>
            </div>
          </div>
          <div v-if="recentRecords.length" class="data-list recent-records">
            <article
              v-for="(record, index) in recentRecords"
              :key="record._id || record.id || index"
              class="record-row"
            >
              <span class="record-dot" aria-hidden="true"></span>
              <div>
                <strong>{{
                  record.title ||
                  record.name ||
                  record.topic ||
                  record.type ||
                  "學習記錄"
                }}</strong>
                <small>{{
                  formatDate(
                    record.completedAt ||
                      record.updatedAt ||
                      record.created_at ||
                      record.createdAt
                  )
                }}</small>
              </div>
            </article>
          </div>
          <p v-else class="no-records">目前尚無學習記錄。</p>
        </template>
      </article>
    </section>
    <p v-if="authUser && syncError" class="sync-warning" role="status">
      {{ syncError }}
    </p>
  </main>
</template>

<script>
import { computed } from "vue";
import { useStore } from "vuex";

export default {
  name: "HomePage",
  setup() {
    const store = useStore();
    const authUser = computed(() => store.state.auth.user);
    const courses = computed(() => store.state.courses);
    const records = computed(() => store.state.records);
    const learningPlans = computed(() => store.state.learningPlans);
    const achievements = computed(() => store.state.achievements);
    const syncError = computed(() => store.state.syncError);
    const recentRecords = computed(() =>
      [...achievements.value, ...records.value]
        .sort((a, b) => {
          const aDate = new Date(
            a.completedAt || a.updatedAt || a.created_at || 0
          );
          const bDate = new Date(
            b.completedAt || b.updatedAt || b.created_at || 0
          );
          return bDate - aDate;
        })
        .slice(0, 4)
    );

    const formatDate = (value) => {
      if (!value) return "";
      const date = new Date(value);
      return Number.isNaN(date.getTime())
        ? ""
        : date.toLocaleDateString("zh-TW");
    };

    return {
      authUser,
      courses,
      records,
      learningPlans,
      achievements,
      syncError,
      recentRecords,
      formatDate,
    };
  },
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

.data-list {
  display: grid;
  gap: 8px;
  max-height: 230px;
  margin-top: 18px;
  overflow: auto;
  border-top: 1px solid #eee9df;
  padding-top: 13px;
}

.data-row,
.record-row {
  display: flex;
  min-width: 0;
  align-items: center;
  gap: 10px;
  padding: 8px 4px;
}

.row-marker {
  display: grid;
  width: 29px;
  height: 29px;
  flex: 0 0 29px;
  place-items: center;
  border-radius: 9px;
  color: $accent;
  background: #e8edf1;
  font-size: 9px;
  font-weight: 700;
}

.data-row div,
.record-row div {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}
.data-row strong,
.record-row strong {
  overflow: hidden;
  color: $accent-dark;
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.data-row small,
.record-row small {
  overflow: hidden;
  color: #929895;
  font-size: 9px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.record-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-top: 18px;
  padding: 12px 0;
  border-top: 1px solid #eee9df;
  border-bottom: 1px solid #eee9df;
}

.record-summary div {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.record-summary strong {
  color: $accent-dark;
  font-size: 17px;
  line-height: 1.2;
}
.record-summary span {
  color: #929895;
  font-size: 9px;
}
.recent-records {
  max-height: 130px;
  margin-top: 8px;
  padding-top: 5px;
  border-top: 0;
}
.record-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  border-radius: 50%;
  background: $gold;
}
.no-records {
  margin: 14px 0 0;
  color: $muted;
  font-size: 10px;
  text-align: center;
}

.sync-warning {
  max-width: 1250px;
  margin: 12px auto 0;
  color: #9a5c4f;
  font-size: 10px;
}

@media (max-width: 700px) {
  .home-page {
    padding: 18px 14px 30px;
  }

  .welcome-banner {
    min-height: 145px;
    flex-direction: column;
    align-items: flex-start;
    gap: 13px;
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
