<template>
  <div class="browse">
    <header class="browse-header">
      <button @click="$router.push('/')" class="back-btn">← 返回</button>
      <h1>{{ bookName }}</h1>
      <button @click="$router.push('/study/' + bookId)" class="start-btn">开始背</button>
    </header>

    <div class="search-box">
      <input v-model="searchQuery" placeholder="搜索单词..." class="search-input" />
    </div>

    <div class="stats-bar" v-if="stats">
      <span>新词 {{ stats.new_words }}</span>
      <span>学习中 {{ stats.learning_words }}</span>
      <span>已掌握 {{ stats.known_words }}</span>
      <span>待复习 {{ stats.review_words }}</span>
    </div>

    <div class="progress-summary" v-if="stats">
      <div class="progress-track">
        <div class="progress-fill" :style="{ width: stats.completed_percent + '%' }"></div>
      </div>
      <span class="progress-text">{{ stats.completed_percent }}% 已掌握</span>
    </div>

    <div class="word-list">
      <div v-for="w in filteredWords" :key="w.id" class="word-item" @click="$router.push('/word/' + w.id)">
        <div class="word-main">
          <strong>{{ highlightText(w.word) }}</strong>
          <p class="meaning">{{ w.chinese_meaning || '暂无释义' }}</p>
        </div>
        <span v-if="w.can_breakdown" class="badge">可拆解</span>
      </div>
      <p v-if="!filteredWords.length" class="no-results">没有找到匹配的单词</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getWords, getStats } from '../api'

const props = defineProps({ bookId: String })
const words = ref([])
const stats = ref(null)
const bookName = ref('单词浏览')
const searchQuery = ref('')

const filteredWords = computed(() => {
  if (!searchQuery.value) return words.value
  const q = searchQuery.value.toLowerCase()
  return words.value.filter(w =>
    w.word.toLowerCase().includes(q) ||
    (w.chinese_meaning && w.chinese_meaning.includes(q))
  )
})

function highlightText(text) {
  return text
}

onMounted(async () => {
  const [wRes, sRes] = await Promise.all([
    getWords(Number(props.bookId)),
    getStats(Number(props.bookId)),
  ])
  words.value = wRes.data
  stats.value = sRes.data
  if (words.value.length) bookName.value = '单词浏览'
})
</script>

<style scoped>
.browse { padding: 20px; }
.browse-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.browse-header h1 { font-size: 16px; flex: 1; text-align: center; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; }
.start-btn { background: #4a90d9; color: #fff; border: none; padding: 6px 14px; border-radius: 6px; cursor: pointer; font-size: 13px; }
.search-box { margin-bottom: 12px; }
.search-input {
  width: 100%; padding: 10px 14px; border: 1px solid #ddd; border-radius: 8px;
  font-size: 14px; outline: none; transition: border 0.2s;
}
.search-input:focus { border-color: #4a90d9; }
.stats-bar { display: flex; gap: 6px; margin-bottom: 8px; flex-wrap: wrap; }
.stats-bar span { background: #f0f0f0; padding: 3px 10px; border-radius: 8px; font-size: 12px; color: #666; }
.progress-summary { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; }
.progress-track { flex: 1; height: 6px; background: #e0e0e0; border-radius: 3px; }
.progress-fill { height: 100%; background: #4a90d9; border-radius: 3px; transition: width 0.3s; }
.progress-text { font-size: 12px; color: #666; white-space: nowrap; }
.word-list { display: flex; flex-direction: column; gap: 6px; }
.word-item { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: #f8f9fa; border-radius: 8px; cursor: pointer; transition: background 0.15s; }
.word-item:hover { background: #f0f4ff; }
.word-main strong { font-size: 15px; }
.word-main .meaning { font-size: 12px; color: #999; margin-top: 2px; }
.badge { background: #e8f0fe; color: #4a90d9; padding: 2px 8px; border-radius: 8px; font-size: 11px; flex-shrink: 0; }
.no-results { text-align: center; padding: 40px; color: #ccc; font-size: 14px; }
</style>