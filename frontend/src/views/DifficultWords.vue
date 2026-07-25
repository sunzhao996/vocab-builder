<template>
  <div class="difficult">
    <header class="page-header">
      <h1>💪 生词本</h1>
      <button @click="$router.push('/')" class="back-btn">返回</button>
    </header>

    <div class="tabs">
      <button :class="['tab', { active: tab === 'pending' }]" @click="switchTab('pending')">待学习 ({{ pendingCount }})</button>
      <button :class="['tab', { active: tab === 'learned' }]" @click="switchTab('learned')">已学习 ({{ learnedCount }})</button>
    </div>

    <!-- Studying Mode -->
    <div v-if="studying && currentWord" class="study-card">
      <div class="study-counter">{{ studiedToday }}/{{ pendingWords.length }}</div>
      <h1 class="study-word">{{ currentWord.word }}</h1>
      <p class="study-meaning">{{ currentWord.chinese_meaning }}</p>

      <div v-if="showDetail && studyDetail" class="study-detail">
        <div v-if="studyDetail.etymology" class="sd-section"><h4>词源</h4><p>{{ studyDetail.etymology }}</p></div>
        <div v-if="relatedList.length" class="sd-section"><h4>同源词</h4><div class="sd-tags"><span v-for="w in relatedList" :key="w" class="sd-tag">{{ w }}</span></div></div>
      </div>

      <div class="study-actions">
        <button v-if="!showDetail" @click="handleForgot" class="s-btn s-forgot">忘了</button>
        <button v-if="!showDetail" @click="handleLearned" class="s-btn s-learned">记住了</button>
        <button v-if="showDetail" @click="nextStudyWord" class="s-btn s-next">继续背诵 →</button>
      </div>
      <button v-if="studying" @click="stopStudy" class="stop-btn">结束背诵</button>
    </div>

    <!-- Pending List -->
    <div v-if="tab === 'pending' && !studying" class="word-list">
      <button v-if="pendingWords.length" @click="startStudy" class="start-btn">开始背诵 ({{ pendingWords.length }})</button>
      <div v-for="w in pendingWords" :key="w.word_id" class="word-item" @click="$router.push('/word/' + w.word_id)">
        <div class="word-info"><strong>{{ w.word }}</strong><p class="meaning">{{ w.chinese_meaning || '' }}</p></div>
      </div>
      <p v-if="!pendingWords.length" class="empty">没有待学习的生词</p>
    </div>

    <!-- Learned List -->
    <div v-if="tab === 'learned'" class="word-list">
      <div v-for="w in learnedWords" :key="w.word_id" class="word-item learned-item" @click="$router.push('/word/' + w.word_id)">
        <div class="word-info"><strong>{{ w.word }}</strong><p class="meaning">{{ w.chinese_meaning || '' }}</p></div>
      </div>
      <p v-if="!learnedWords.length" class="empty">还没有已学习的生词</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getDifficultWords, getDifficultStudyWord, markLearned, getWordDetail } from '../api'

const tab = ref('pending')
const words = ref([])
const studying = ref(false)
const currentWord = ref(null)
const showDetail = ref(false)
const studyDetail = ref(null)
const studiedToday = ref(0)
const studyIndex = ref(0)

const pendingWords = computed(() => words.value.filter(w => w.status === 'pending'))
const learnedWords = computed(() => words.value.filter(w => w.status === 'learned'))
const pendingCount = computed(() => pendingWords.value.length)
const learnedCount = computed(() => learnedWords.value.length)

const relatedList = computed(() => {
  if (!studyDetail.value?.related_words) return []
  try { return JSON.parse(studyDetail.value.related_words.replace(/'/g, '"')) }
  catch { return [] }
})

function switchTab(t) {
  tab.value = t
  studying.value = false
}

async function fetchWords() {
  const res = await getDifficultWords()
  words.value = res.data
}

function startStudy() {
  studying.value = true
  studiedToday.value = 0
  studyIndex.value = 0
  showDetail.value = false
  studyDetail.value = null
  loadStudyWord()
}

function stopStudy() {
  studying.value = false
  currentWord.value = null
  tab.value = 'pending'
}

async function loadStudyWord() {
  try {
    const res = await getDifficultStudyWord()
    const d = res.data
    currentWord.value = { id: d.word_id, word: d.word, chinese_meaning: d.chinese_meaning || '' }
  } catch {
    currentWord.value = null
  }
}

async function handleForgot() {
  if (!currentWord.value) return
  showDetail.value = true
  studyDetail.value = null
  try {
    const r = await getWordDetail(currentWord.value.id)
    studyDetail.value = r.data
  } catch {}
}

async function handleLearned() {
  if (!currentWord.value) return
  // Move the word from pending to learned locally AND call API
  const wid = currentWord.value.id
  try {
    await markLearned(wid)
    // Update local list
    const w = words.value.find(w => w.word_id === wid)
    if (w) w.status = 'learned'
    studiedToday.value++
  } catch (e) {
    alert("错误: " + JSON.stringify(e?.response?.data || e?.message || e))
  }
  showDetail.value = true
  studyDetail.value = null
  try {
    const r = await getWordDetail(currentWord.value.id)
    studyDetail.value = r.data
  } catch {}
}

function nextStudyWord() {
  showDetail.value = false
  studyDetail.value = null
  loadStudyWord()
}

const route = useRoute()

onMounted(async () => {
  await fetchWords()
  if (route.query.study === '1' && pendingWords.value.length) {
    startStudy()
  }
})
</script>

<style scoped>
.difficult { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.page-header h1 { font-size: 18px; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; }
.tabs { display: flex; gap: 4px; background: #f0f0f0; padding: 3px; border-radius: 8px; margin-bottom: 16px; }
.tab { flex: 1; padding: 8px; border: none; background: none; border-radius: 6px; font-size: 13px; cursor: pointer; color: #666; }
.tab.active { background: #fff; color: #4a90d9; font-weight: 500; box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
.word-list { display: flex; flex-direction: column; gap: 6px; }
.word-item { padding: 14px; background: #fff5f5; border: 1px solid #ffe0e0; border-radius: 8px; cursor: pointer; }
.learned-item { background: #f0fff0; border-color: #d0f0d0; }
.word-info strong { font-size: 15px; }
.word-info .meaning { font-size: 12px; color: #999; margin-top: 2px; }
.start-btn { display: block; width: 100%; padding: 14px; margin-top: 12px; background: #4a90d9; color: #fff; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }
.empty { text-align: center; padding: 40px; color: #ccc; font-size: 14px; }
.study-card { text-align: center; }
.study-counter { font-size: 12px; color: #ccc; margin-bottom: 16px; }
.study-word { font-size: 36px; letter-spacing: 2px; margin-bottom: 8px; }
.study-meaning { font-size: 16px; color: #666; margin-bottom: 40px; }
.study-actions { display: flex; gap: 12px; justify-content: center; margin-bottom: 16px; }
.s-btn { padding: 14px 36px; border-radius: 8px; font-size: 16px; cursor: pointer; border: none; }
.s-forgot { background: #fff; color: #e67e22; border: 2px solid #e67e22; }
.s-learned { background: #4a90d9; color: #fff; }
.s-next { background: #4a90d9; color: #fff; width: 100%; }
.study-detail { text-align: left; margin: 0 0 16px 0; }
.sd-section { margin-bottom: 12px; padding: 14px; background: #f8f9fa; border-radius: 10px; }
.sd-section h4 { font-size: 13px; color: #999; margin-bottom: 6px; }
.sd-section p { font-size: 14px; line-height: 1.7; color: #444; }
.sd-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.sd-tag { background: #e8f0fe; color: #4a90d9; padding: 4px 12px; border-radius: 12px; font-size: 13px; }
.stop-btn { background: none; border: 1px solid #ddd; color: #999; padding: 6px 20px; border-radius: 6px; font-size: 13px; cursor: pointer; }
</style>