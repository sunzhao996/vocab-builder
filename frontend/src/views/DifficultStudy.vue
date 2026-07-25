<template>
  <div class="ds-page">
    <header class="ds-header">
      <button @click="$router.push('/difficult')" class="back-btn">← 返回</button>
      <span>生词本背诵</span>
      <span class="ds-count">{{ studiedToday }}/{{ totalWords }}</span>
    </header>

    <div v-if="currentWord" class="ds-card">
      <h1 class="ds-word">{{ currentWord.word }}</h1>
      <p class="ds-meaning">{{ currentWord.chinese_meaning }}</p>

      <div v-if="showDetail" class="ds-detail">
        <div v-if="detailData" class="ds-detail-content">
          <div v-if="detailData.etymology" class="ds-section">
            <h4>词源</h4>
            <p>{{ detailData.etymology }}</p>
          </div>
          <div v-if="detailData.related_words" class="ds-section">
            <h4>同源词</h4>
            <div class="ds-tags">
              <span v-for="w in relatedList" :key="w" class="ds-tag">{{ w }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="ds-actions">
        <button v-if="!showDetail" @click="handleForgot" class="ds-btn ds-forgot">忘了</button>
        <button v-if="!showDetail" @click="handleLearned" class="ds-btn ds-learned">记住了</button>
        <button v-if="showDetail" @click="nextWord" class="ds-btn ds-next">继续背诵 →</button>
      </div>
    </div>

    <div v-else class="ds-empty">
      <p v-if="loading">加载中...</p>
      <p v-else>没有待学习的生词</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getDifficultStudyWord, markLearned, getWordDetail } from '../api'

const currentWord = ref(null)
const detailData = ref(null)
const showDetail = ref(false)
const studiedToday = ref(0)
const totalWords = ref(0)
const loading = ref(true)

const relatedList = computed(() => {
  if (!detailData.value?.related_words) return []
  try { return JSON.parse(detailData.value.related_words.replace(/'/g, '"')) }
  catch { return [] }
})

async function fetchWord() {
  loading.value = true
  try {
    const res = await getDifficultStudyWord()
    currentWord.value = { id: res.data.word_id, word: res.data.word, chinese_meaning: res.data.chinese_meaning || '' }
  } catch {
    currentWord.value = null
  }
  loading.value = false
}

async function handleForgot() {
  if (!currentWord.value) return
  showDetail.value = true
  detailData.value = null
  try {
    const r = await getWordDetail(currentWord.value.id)
    detailData.value = r.data
  } catch {}
}

async function handleLearned() {
  if (!currentWord.value) return
  try {
    await markLearned(currentWord.value.id)
  } catch (e) { alert("错误: " + JSON.stringify(e?.response?.data || e?.message || e)) }
  showDetail.value = true
  detailData.value = null
  studiedToday.value++
  try {
    const r = await getWordDetail(currentWord.value.id)
    detailData.value = r.data
  } catch {}
}

function nextWord() {
  showDetail.value = false
  detailData.value = null
  fetchWord()
}

onMounted(async () => {
  await fetchWord()
  try {
    const r = await getDifficultStudyWord() // refresh not needed, just for count
  } catch {}
})
</script>

<style scoped>
.ds-page { padding: 20px; min-height: 80vh; }
.ds-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; }
.ds-count { font-size: 13px; color: #999; background: #f0f0f0; padding: 4px 10px; border-radius: 10px; }
.ds-card { text-align: center; }
.ds-word { font-size: 36px; letter-spacing: 2px; margin-bottom: 8px; }
.ds-meaning { font-size: 16px; color: #666; margin-bottom: 40px; }
.ds-actions { display: flex; gap: 12px; justify-content: center; }
.ds-btn { padding: 14px 36px; border-radius: 8px; font-size: 16px; cursor: pointer; border: none; }
.ds-forgot { background: #fff; color: #e67e22; border: 2px solid #e67e22; }
.ds-learned { background: #4a90d9; color: #fff; }
.ds-next { background: #4a90d9; color: #fff; width: 100%; }
.ds-detail { text-align: left; margin: 20px 0; }
.ds-section { margin-bottom: 16px; padding: 16px; background: #f8f9fa; border-radius: 10px; }
.ds-section h4 { font-size: 13px; color: #999; margin-bottom: 8px; }
.ds-section p { font-size: 14px; line-height: 1.7; color: #444; }
.ds-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.ds-tag { background: #e8f0fe; color: #4a90d9; padding: 4px 12px; border-radius: 12px; font-size: 13px; }
.ds-empty { text-align: center; padding-top: 100px; color: #999; }
</style>