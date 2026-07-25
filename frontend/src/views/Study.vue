<template>
  <div class="study">
    <header class="study-header">
      <button @click="$router.push('/')" class="back-btn">← 返回</button>
      <div class="mode-selector">
        <button v-if="!isReview" :class="{ active: mode === 'normal' }" @click="switchMode('normal')">顺序</button>
        <button v-if="!isReview" :class="{ active: mode === 'random' }" @click="switchMode('random')">随机</button>
        <button v-else class="review-tag active">复习中</button>
      </div>
    </header>

    <!-- Word Card -->
    <div v-if="currentWord && !showDetail" class="card">
      <div class="card-number">
      <template v-if="isReview">已复习: {{ reviewedInSession }}/{{ reviewTotal }}</template>
      <template v-else-if="isDifficult">已复习: {{ reviewedInSession }}/{{ difficultTotal }}</template>
      <template v-else>今日任务: {{ studiedToday }}/{{ dailyGoal }}</template>
    </div>
      <h1 class="word-text">{{ currentWord.word }}</h1>
      <div class="hint">点击下方按钮查看详情</div>
      <div class="actions">
        <button @click="goBack" class="btn-prev" v-if="prevWordInfo" :disabled="processing">← 上一个</button>
        <button v-if="isDifficult" @click="handleForgot" class="btn-forgot" :disabled="processing">忘了</button>
        <button v-if="!isDifficult" @click="handleHard" class="btn-hard" :disabled="processing">加入生词本</button>
        <button @click="handleNext" class="btn-next" :disabled="processing">{{ isDifficult ? "记住了" : (isReview ? "学会了 ✓" : "我会了 →") }}</button>
      </div>
    </div>

    <!-- Loading -->
    <div v-else-if="loading" class="loading-state">
      <p>加载中...</p>
    </div>

    <!-- Done -->
    <div v-if="!showDetail && !currentWord && !loading" class="done">
      <div class="done-icon">✓</div>
      <p>全部完成！</p>
      <p class="sub">{{ isReview ? '所有单词已掌握' : '太棒了，继续加油' }}</p>
      <div class="done-actions">
        <button @click="$router.push('/')" class="btn-next">返回首页</button>
      </div>
    </div>

    <!-- Detail Panel Inline -->
    <div v-if="showDetail && !wordDetail" class="detail-panel">
      <div class="loading-state"><p>加载详解...</p></div>
    </div>
    <div v-if="showDetail && wordDetail" class="detail-panel">
      <div class="detail-header">
        <h1 class="detail-word">{{ wordDetail.word }}</h1>
        <span v-if="wordDetail.can_breakdown" class="breakdown-badge">可拆解</span>
      </div>
      <p class="detail-meaning">{{ wordDetail.chinese_meaning }}</p>

      <div v-if="wordDetail.can_breakdown" class="detail-section detail-breakdown">
        <h4>词根拆解</h4>
        <p class="breakdown-text">{{ wordDetail.root_breakdown }}</p>
      </div>

      <div v-if="wordDetail.etymology" class="detail-section">
        <h4>词源解释</h4>
        <p class="etymology-text">{{ wordDetail.etymology }}</p>
      </div>

      <div v-if="relatedWords.length" class="detail-section">
        <h4>同源词</h4>
        <div class="related-tags">
          <span v-for="w in relatedWords" :key="w" class="tag">{{ w }}</span>
        </div>
      </div>

      <button @click="continueDetail" class="continue-btn">继续背诵 →</button>
    </div>

    <!-- Daily Complete Modal -->
    <div v-if="showDailyComplete" class="modal-overlay" @click="dismissDailyModal">
      <div class="daily-modal">
        <div class="modal-icon">☆</div>
        <h3>今日任务已完成！</h3>
        <p>今天已经背了 <strong>{{ dailyGoal }}</strong> 个单词</p>
        <p class="modal-sub">太棒了，继续保持！</p>
        <button @click="dismissDailyModal" class="modal-btn">继续背诵</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getStudyWord, updateProgress, addDifficultWord, getDailyProgress, getWordDetail, resetProgress, removeDifficultWord, getStats } from '../api'

const props = defineProps({ bookId: String })
const route = useRoute()
const router = useRouter()
const currentWord = ref(null)
const mode = ref(route.query.mode || "normal")
const offset = ref(0)
const isReview = ref(route.query.mode === 'review')
const isDifficult = computed(() => mode.value === 'difficult')
const loading = ref(true)
const studiedToday = ref(0)
const dailyGoal = ref(50)
const showDailyComplete = ref(false)
const showDetail = ref(false)
const wordDetail = ref(null)
const nextWordCache = ref(null)
const reviewTotal = ref(0)
const difficultTotal = ref(0)
const reviewedInSession = ref(0)
const prevWordInfo = ref(null)
const processing = ref(false)

const relatedWords = computed(() => {
  if (!wordDetail.value?.related_words) return []
  try { return JSON.parse(wordDetail.value.related_words.replace(/'/g, '"')) }
  catch { return [] }
})

function saveSession() {
  const data = { offset: offset.value, mode: mode.value }
  localStorage.setItem('study_' + props.bookId, JSON.stringify(data))
}

function loadSession() {
  const saved = localStorage.getItem('study_' + props.bookId)
  if (saved) {
    try {
      const data = JSON.parse(saved)
      offset.value = data.offset || 0
      if (!route.query.mode) {
        mode.value = data.mode || "normal"
      }
    } catch {}
  }
}

function switchMode(m) {
  mode.value = m
  isReview.value = false
  offset.value = 0
  saveSession()
  currentWord.value = null
  reviewedInSession.value = 0
  fetchWord()
}

async function fetchWord() {
  loading.value = true
  try {
    const res = await getStudyWord(Number(props.bookId), mode.value, offset.value)
    currentWord.value = res.data
  } catch {
    currentWord.value = null
  }
  loading.value = false
}

async function fetchDailyProgress() {
  try {
    const r = await getDailyProgress()
    studiedToday.value = r.data.studied_today
    const saved = localStorage.getItem('dailyGoal')
    if (saved) dailyGoal.value = parseInt(saved, 10)
  } catch {}
}

async function checkDailyGoal() {
  const saved = localStorage.getItem('dailyGoal')
  if (saved) dailyGoal.value = parseInt(saved, 10)
  if (studiedToday.value == dailyGoal.value) {
    showDailyComplete.value = true
  }
}

async function fetchDetail() {
  if (!currentWord.value) return
  try {
    const res = await getWordDetail(currentWord.value.id)
    wordDetail.value = res.data
  } catch {
    // If detail fetch fails, show whatever we have from the word itself
    wordDetail.value = { word: currentWord.value.word, chinese_meaning: currentWord.value.chinese_meaning || '', can_breakdown: 0, root_breakdown: '', etymology: '', related_words: '' }
  }
}

function continueDetail() {
  showDetail.value = false
  wordDetail.value = null
  if (nextWordCache.value) {
    currentWord.value = nextWordCache.value
    nextWordCache.value = null
    offset.value++
    saveSession()
    wordDetail.value ? Promise.resolve() : fetchDetail()  // Pre-fetch detail for the new word
  } else {
    offset.value++
    saveSession()
    currentWord.value = null
    loading.value = true
    fetchWord()
  }
}

async function prefetchNext() {
  try {
    const next = offset.value + 1
    const res = await getStudyWord(Number(props.bookId), mode.value, next)
    nextWordCache.value = res.data || null
  } catch { nextWordCache.value = null }
}

async function goBack() {
  if (!prevWordInfo.value) return
  const info = prevWordInfo.value
  try {
    if (info.action === "difficult") {
      await removeDifficultWord(info.wordId)
    } else {
      await resetProgress(info.wordId)
    }
  } catch {}
  showDetail.value = false
  wordDetail.value = null
  offset.value = info.offset
  currentWord.value = { id: info.wordId, word: info.text }
  prevWordInfo.value = null
  nextWordCache.value = null
  fetchDetail()
}

function dismissDailyModal() {
  showDailyComplete.value = false
  showDetail.value = true
  fetchDetail()
}

async function handleNext() {
  if (!currentWord.value) return
  if (isReview.value || isDifficult.value) reviewedInSession.value++
  const status = isReview.value ? 'known' : 'review'
  prevWordInfo.value = { wordId: currentWord.value.id, text: currentWord.value.word, offset: offset.value, action: status }
  showDetail.value = true
  await Promise.all([
    updateProgress(currentWord.value.id, status),
    wordDetail.value ? Promise.resolve() : fetchDetail()
  ])
  studiedToday.value++
  await checkDailyGoal()
  if (showDailyComplete.value) showDetail.value = false
  // Pre-fetch next word and its detail
  prefetchNext()
}

async function handleHard() {
  if (!currentWord.value) return
  prevWordInfo.value = { wordId: currentWord.value.id, text: currentWord.value.word, offset: offset.value, action: 'difficult' }
  showDetail.value = true
  await Promise.all([
    addDifficultWord(currentWord.value.id).catch(() => {}),
    wordDetail.value ? Promise.resolve() : fetchDetail()
  ])
  studiedToday.value++
  await checkDailyGoal()
  if (showDailyComplete.value) showDetail.value = false
  prefetchNext()
}

async function handleForgot() {
  if (!currentWord.value || processing.value) return
  processing.value = true
  prevWordInfo.value = { wordId: currentWord.value.id, text: currentWord.value.word, offset: offset.value, action: "forgot" }
  showDetail.value = true
  await fetchDetail()
  offset.value++
  saveSession()
  await checkDailyGoal()
  if (showDailyComplete.value) showDetail.value = false
  prefetchNext()
  processing.value = false
}

onMounted(async () => {
  loadSession()
  if (isReview.value || isDifficult.value) {
    offset.value = 0
    reviewedInSession.value = 0
  }
  await Promise.all([
    fetchDailyProgress(),
    fetchWord()
  ])
  // Pre-fetch word detail while user reads the card
  if (currentWord.value) fetchDetail()
  try {
    const res = await getStats(Number(props.bookId))
    reviewTotal.value = res.data.review_words || 0
    difficultTotal.value = res.data.learning_words || 0
  } catch {}
})
</script>

<style scoped>
.study { padding: 20px; min-height: 80vh; display: flex; flex-direction: column; }
.study-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; }
.mode-selector { display: flex; gap: 4px; background: #f0f0f0; padding: 3px; border-radius: 8px; }
.mode-selector button { background: none; border: none; padding: 5px 12px; font-size: 12px; border-radius: 6px; cursor: pointer; color: #666; transition: all 0.15s; }
.mode-selector button.active { background: #fff; color: #4a90d9; font-weight: 500; box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
.review-tag { color: #e67e22 !important; }
.review-tag.active { color: #e67e22 !important; background: #fff !important; }
.card { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 20px 0; }
.card-number { font-size: 12px; color: #ccc; margin-bottom: 20px; }
.word-text { font-size: 38px; letter-spacing: 2px; font-weight: 600; margin-bottom: 12px; }
.hint { font-size: 13px; color: #ccc; margin-bottom: 60px; }
.actions { display: flex; gap: 12px; }
.btn-next { padding: 14px 36px; background: #4a90d9; color: #fff; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }
.btn-prev { padding: 14px 20px; background: #fff; color: #666; border: 2px solid #ddd; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-forgot { padding: 14px 20px; background: #fff; color: #e67e22; border: 2px solid #e67e22; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-hard { padding: 14px 36px; background: #fff; color: #e74c3c; border: 2px solid #e74c3c; border-radius: 8px; font-size: 16px; cursor: pointer; }
.loading-state { flex: 1; display: flex; align-items: center; justify-content: center; color: #999; }
.done { text-align: center; padding-top: 100px; }
.done-icon { width: 64px; height: 64px; background: #e8f5e9; color: #2e7d32; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 28px; margin: 0 auto 16px; }
.done p { font-size: 22px; }
.done .sub { font-size: 14px; color: #999; margin-top: 6px; margin-bottom: 32px; }
.done-actions { display: flex; flex-direction: column; gap: 10px; align-items: center; }

/* Detail panel */
.detail-panel { }
.detail-header { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }
.detail-word { font-size: 28px; margin: 0; }
.breakdown-badge { background: #e8f5e9; color: #2e7d32; font-size: 12px; padding: 3px 10px; border-radius: 12px; }
.detail-meaning { font-size: 18px; color: #333; margin-bottom: 24px; line-height: 1.6; }
.detail-section { margin-bottom: 16px; padding: 16px; background: #f8f9fa; border-radius: 10px; }
.detail-section h4 { font-size: 13px; color: #999; margin-bottom: 8px; }
.detail-breakdown { background: #eef4ff; border-left: 3px solid #4a90d9; }
.breakdown-text { font-size: 16px; color: #4a90d9; font-weight: 600; letter-spacing: 1px; }
.etymology-text { font-size: 14px; line-height: 1.8; color: #444; }
.related-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.tag { background: #e8f0fe; color: #4a90d9; padding: 5px 14px; border-radius: 14px; font-size: 13px; }
.continue-btn { display: block; width: 100%; padding: 14px; margin-top: 20px; background: #4a90d9; color: #fff; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 100; }
.daily-modal { background: #fff; padding: 32px 24px; border-radius: 16px; width: 300px; text-align: center; animation: popIn 0.3s ease; }
@keyframes popIn { 0% { transform: scale(0.8); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }
.modal-icon { font-size: 48px; margin-bottom: 12px; }
.daily-modal h3 { font-size: 20px; margin-bottom: 8px; color: #333; }
.daily-modal p { font-size: 14px; color: #666; margin-bottom: 4px; }
.daily-modal .modal-sub { font-size: 12px; color: #999; margin-bottom: 20px; }
.modal-btn { padding: 10px 32px; background: #4a90d9; color: #fff; border: none; border-radius: 8px; font-size: 15px; cursor: pointer; }
</style>