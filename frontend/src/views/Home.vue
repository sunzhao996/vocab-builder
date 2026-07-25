<template>
  <div class="home">
    <header class="home-header">
      <h1>词根词缀背单词</h1>
      <p>通过词源理解单词，记得更牢</p>
    </header>

    <div class="daily-card">
      <div class="daily-header">
        <h3>每日任务</h3>
        <button @click="showGoalModal = true" class="daily-set-btn">{{ dailyGoal }} 词/天</button>
      </div>
      <div class="daily-progress">
        <span class="daily-count">{{ studiedToday }} / {{ dailyGoal }}</span>
        <div class="progress-track">
          <div class="progress-fill" :style="{ width: dailyPercent + '%' }" :class="{ complete: dailyPercent >= 100 }"></div>
        </div>
        <span class="daily-status" v-if="dailyPercent >= 100">今日完成</span>
        <span class="daily-status" v-else>还差 {{ dailyGoal - studiedToday }} 词</span>
      </div>
    </div>

    <div class="quick-actions">
      <button @click="startReview" class="action-btn review-btn">
        <span class="action-icon">🔄</span>
        <span class="action-text">开始复习</span>
        <span v-if="firstReviewBook" class="action-badge">{{ firstReviewBook.review_words }}</span>
      </button>
      <button @click="startDifficult" class="action-btn difficult-btn">
        <span class="action-icon">💪</span>
        <span class="action-text">背诵生词本</span>
        <span v-if="totalDifficult > 0" class="action-badge">{{ totalDifficult }}</span>
      </button>
    </div>

    <div class="summary-card" v-if="store.books.length">
      <div class="summary-item">
        <span class="num">{{ totalStats.total_words }}</span>
        <span class="label">总单词</span>
      </div>
      <div class="summary-item">
        <span class="num">{{ totalStats.known_words }}</span>
        <span class="label">已掌握</span>
      </div>
      <div class="summary-item">
        <span class="num">{{ totalStats.review_words }}</span>
        <span class="label">待复习</span>
      </div>
      <div class="summary-item">
        <span class="num">{{ totalDifficult }}</span>
        <span class="label">生词本</span>
      </div>
    </div>

    <div v-if="store.books.length" class="start-card" @click="$router.push('/study/' + store.books[0].id)">
      <div class="start-icon">▶</div>
      <div class="start-body">
        <h3>开始背诵</h3>
        <p class="start-book">{{ store.books[0].name }}</p>
        <p class="start-progress">已掌握 {{ store.books[0].known_words }}/{{ store.books[0].total_words }} · 继续学习</p>
      </div>
    </div>

    <section class="book-list">
      <h2>单词书详情</h2>
      <div v-for="book in store.books" :key="book.id" class="book-card">
        <div class="book-info" @click="$router.push('/browse/' + book.id)">
          <h3>{{ book.name }}</h3>
          <p class="book-desc">{{ book.description || '暂无描述' }}</p>
          <div class="progress-track">
            <div class="progress-fill" :style="{ width: progressPct(book) + '%' }"></div>
          </div>
          <p class="stats">{{ book.known_words }}/{{ book.total_words }} 已掌握 · {{ book.review_words }} 待复习 · {{ book.total_words - book.studied_words }} 未学</p>
        </div>
      </div>
    </section>

    <div v-if="!store.books.length" class="empty">
      <p>还没有单词书</p>
      <p class="sub">去词库添加吧</p>
    </div>

    <div v-if="showGoalModal" class="modal-overlay" @click.self="showGoalModal = false">
      <div class="modal">
        <h3>设置每日目标</h3>
        <p class="modal-desc">每天计划背多少个单词？</p>
        <div class="goal-input-group">
          <button @click="dailyGoal = Math.max(5, dailyGoal - 5)" class="goal-adj">-5</button>
          <input v-model.number="dailyGoal" type="number" min="5" max="500" class="goal-input" />
          <button @click="dailyGoal = Math.min(500, dailyGoal + 5)" class="goal-adj">+5</button>
        </div>
        <div class="presets">
          <button v-for="n in [20, 30, 50, 80, 100]" :key="n" @click="dailyGoal = n"
            :class="['preset-btn', { active: dailyGoal === n }]">{{ n }}</button>
        </div>
        <button @click="saveGoal" class="btn-primary modal-btn">确定</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useWordStore } from '../stores/wordStore'
import { getDailyProgress, getDifficultWords } from '../api'

const store = useWordStore()
const showGoalModal = ref(false)
const studiedToday = ref(0)
const dailyGoal = ref(50)
const totalDifficult = ref(0)

const firstReviewBook = computed(() => store.books.find(b => b.review_words > 0))

const totalStats = computed(() => {
  const s = { total_words: 0, known_words: 0, review_words: 0, new_words: 0 }
  for (const b of store.books) {
    s.total_words += b.total_words
    s.known_words += b.known_words
    s.review_words += b.review_words
    s.new_words += b.total_words - b.studied_words
  }
  return s
})

const dailyPercent = computed(() => {
  return Math.min(100, Math.round(studiedToday.value / dailyGoal.value * 100))
})

const router = useRouter()

function startReview() {
  const book = store.books.find(b => b.review_words > 0)
  if (book) router.push('/study/' + book.id + '?mode=review')
}

function startDifficult() {
  router.push('/difficult?study=1')
}

function progressPct(book) {
  return book.total_words ? Math.round(book.known_words / book.total_words * 100) : 0
}

function saveGoal() {
  localStorage.setItem('dailyGoal', String(dailyGoal.value))
  showGoalModal.value = false
}

onMounted(async () => {
  const saved = localStorage.getItem('dailyGoal')
  if (saved) dailyGoal.value = parseInt(saved, 10)
  await Promise.all([
    store.fetchBooks(),
    getDailyProgress().then(r => { studiedToday.value = r.data.studied_today }).catch(() => {}),
    getDifficultWords().then(r => { totalDifficult.value = r.data.filter(w => w.status === "pending").length }).catch(() => {}),
  ])
})
</script>

<style scoped>
.home { padding: 20px; }
.home-header { text-align: center; margin-bottom: 20px; padding-top: 10px; }
.home-header h1 { font-size: 22px; margin-bottom: 4px; }
.home-header p { color: #999; font-size: 14px; }
.daily-card { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px; padding: 18px; margin-bottom: 20px; color: #fff; }
.daily-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.daily-header h3 { font-size: 15px; font-weight: 500; }
.daily-set-btn { background: rgba(255,255,255,0.2); border: none; color: #fff; padding: 4px 12px; border-radius: 10px; cursor: pointer; font-size: 12px; }
.daily-progress { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.daily-count { font-size: 20px; font-weight: 700; min-width: 80px; }
.daily-progress .progress-track { flex: 1; height: 8px; background: rgba(255,255,255,0.3); border-radius: 4px; min-width: 100px; }
.daily-progress .progress-fill { height: 100%; background: #fff; border-radius: 4px; transition: width 0.5s; }
.daily-progress .progress-fill.complete { background: #4caf50; }
.daily-status { font-size: 12px; opacity: 0.9; }
.quick-actions {
  display: flex; gap: 10px; margin-bottom: 16px;
}
.action-btn {
  flex: 1; display: flex; align-items: center; gap: 8px;
  padding: 14px; border-radius: 10px; border: none; cursor: pointer;
  font-size: 14px; position: relative; transition: transform 0.1s;
}
.action-btn:hover { transform: translateY(-1px); }
.action-btn .action-icon { font-size: 20px; }
.action-btn .action-text { font-weight: 500; }
.action-badge {
  position: absolute; top: -6px; right: -6px;
  background: #e74c3c; color: #fff; font-size: 11px;
  min-width: 20px; height: 20px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700;
}
.review-btn { background: #fffbe6; color: #b8860b; border: 1px solid #fff3c4; }
.difficult-btn { background: #fff5f5; color: #c0392b; border: 1px solid #ffe0e0; }
.summary-card { display: flex; justify-content: space-around; background: #f0f7ff; border-radius: 12px; padding: 16px; margin-bottom: 24px; border: 1px solid #dbeafe; }
.summary-item { display: flex; flex-direction: column; align-items: center; }
.summary-item .num { font-size: 22px; font-weight: 700; color: #4a90d9; }
.summary-item .label { font-size: 11px; color: #666; margin-top: 2px; }
.start-card {
  display: flex; align-items: center; gap: 16px;
  padding: 20px; margin-bottom: 20px;
  background: linear-gradient(135deg, #4a90d9 0%, #357abd 100%);
  border-radius: 14px; cursor: pointer; color: #fff;
  box-shadow: 0 4px 12px rgba(74,144,217,0.3);
  transition: transform 0.15s, box-shadow 0.15s;
}
.start-card:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(74,144,217,0.4); }
.start-icon {
  width: 52px; height: 52px; background: rgba(255,255,255,0.2);
  border-radius: 50%; display: flex; align-items: center;
  justify-content: center; font-size: 22px; flex-shrink: 0;
}
.start-body h3 { font-size: 18px; font-weight: 600; margin-bottom: 2px; }
.start-book { font-size: 13px; opacity: 0.85; margin-bottom: 4px; }
.start-progress { font-size: 12px; opacity: 0.7; }
.book-list h2 { font-size: 15px; margin-bottom: 12px; color: #666; }
.book-card { background: #f8f9fa; border-radius: 10px; padding: 16px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }
.book-info { flex: 1; cursor: pointer; }
.book-info h3 { font-size: 16px; margin-bottom: 2px; }
.book-desc { color: #999; font-size: 12px; margin-bottom: 8px; }
.book-card .progress-track { height: 4px; background: #e0e0e0; border-radius: 2px; margin-bottom: 4px; }
.book-card .progress-fill { height: 100%; background: #4a90d9; border-radius: 2px; transition: width 0.3s; }
.stats { font-size: 11px; color: #888; }


.btn-review { padding: 8px 20px; background: #fff; color: #e67e22; border: 1px solid #e67e22; border-radius: 6px; cursor: pointer; font-size: 13px; }
.empty { text-align: center; padding: 60px 20px; }
.empty p { color: #ccc; font-size: 16px; }
.empty .sub { font-size: 13px; color: #ddd; margin-top: 6px; }
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { background: #fff; padding: 24px; border-radius: 14px; width: 320px; text-align: center; }
.modal h3 { font-size: 18px; margin-bottom: 6px; }
.modal-desc { color: #999; font-size: 13px; margin-bottom: 16px; }
.goal-input-group { display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 12px; }
.goal-adj { width: 44px; height: 44px; border-radius: 50%; border: 1px solid #ddd; background: #fff; font-size: 18px; cursor: pointer; color: #666; }
.goal-input { width: 80px; text-align: center; font-size: 28px; font-weight: 700; border: none; outline: none; color: #4a90d9; }
.presets { display: flex; gap: 8px; justify-content: center; margin-bottom: 16px; }
.preset-btn { padding: 6px 14px; border-radius: 16px; border: 1px solid #ddd; background: #fff; font-size: 13px; cursor: pointer; color: #666; }
.preset-btn.active { background: #4a90d9; color: #fff; border-color: #4a90d9; }
.modal-btn { width: 100%; padding: 12px; font-size: 15px; }
</style>