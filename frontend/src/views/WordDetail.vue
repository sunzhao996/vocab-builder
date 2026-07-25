<template>
  <div class="detail">
    <header class="detail-header">
      <button @click="goBack" class="back-btn">← 继续背诵</button>
    </header>
    <div v-if="word" class="content">
      <div class="word-hero">
        <h1 class="word">{{ word.word }}</h1>
        <span v-if="word.can_breakdown" class="breakdown-badge">可拆解</span>
      </div>
      <p class="meaning">{{ word.chinese_meaning }}</p>

      <div v-if="word.can_breakdown" class="section breakdown-section">
        <h3>词根拆解</h3>
        <p class="breakdown">{{ word.root_breakdown }}</p>
      </div>

      <div v-if="word.etymology" class="section etymology-section">
        <h3>词源解释</h3>
        <p>{{ word.etymology }}</p>
      </div>

      <div v-if="relatedList.length" class="section">
        <h3>同源词</h3>
        <div class="related-tags">
          <span v-for="w in relatedList" :key="w" class="tag">{{ w }}</span>
        </div>
      </div>

      <button @click="goBack" class="continue-btn">继续背诵</button>
    </div>
    <div v-else class="loading">
      <p>加载中...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getWordDetail } from '../api'

const props = defineProps({ wordId: String })
const router = useRouter()
const word = ref(null)

const relatedList = computed(() => {
  if (!word.value?.related_words) return []
  try { return JSON.parse(word.value.related_words.replace(/'/g, '"')) }
  catch { return [] }
})

function goBack() {
  if (window.history.length > 1) router.back()
  else router.push('/')
}

onMounted(async () => {
  try {
    const res = await getWordDetail(Number(props.wordId))
    word.value = res.data
  } catch {
    word.value = { word: '加载失败', chinese_meaning: '请返回重试', can_breakdown: 0, root_breakdown: '', etymology: '', related_words: '' }
  }
})
</script>

<style scoped>
.detail { padding: 20px; min-height: 80vh; }
.detail-header { margin-bottom: 24px; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; padding: 4px 0; }
.word-hero { display: flex; align-items: center; gap: 12px; margin-bottom: 8px; flex-wrap: wrap; }
.word { font-size: 32px; letter-spacing: 1px; }
.breakdown-badge {
  background: #e8f5e9; color: #2e7d32; font-size: 12px; padding: 3px 10px;
  border-radius: 12px; font-weight: 500;
}
.meaning { font-size: 18px; color: #333; margin-bottom: 28px; line-height: 1.6; }
.section { margin-bottom: 20px; padding: 18px; background: #f8f9fa; border-radius: 10px; }
.section h3 { font-size: 13px; color: #999; margin-bottom: 10px; text-transform: uppercase; letter-spacing: 1px; }
.breakdown-section { background: #eef4ff; border-left: 3px solid #4a90d9; }
.breakdown { font-size: 18px; color: #4a90d9; font-weight: 600; letter-spacing: 1px; }
.etymology-section p { font-size: 14px; line-height: 1.8; color: #444; }
.related-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.tag { background: #e8f0fe; color: #4a90d9; padding: 5px 14px; border-radius: 14px; font-size: 13px; font-weight: 500; }
.continue-btn {
  display: block; width: 100%; padding: 14px; margin-top: 24px;
  background: #4a90d9; color: #fff; border: none; border-radius: 8px;
  font-size: 16px; cursor: pointer;
}
.loading { text-align: center; padding: 80px 20px; color: #999; }
</style>