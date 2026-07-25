<template>
  <div class="review">
    <header class="page-header">
      <h1>🔄 复习</h1>
      <button @click="$router.push('/')" class="back-btn">返回</button>
    </header>
    <p class="page-desc">标记为"我会了"的单词，需要再背一次才算掌握</p>

    <div v-if="words.length" class="word-list">
      <button @click="startReview" class="start-btn">开始复习 ({{ words.length }})</button>
      <div v-for="w in words" :key="w.word_id" class="word-item" @click="$router.push('/word/' + w.word_id)">
        <div class="word-info">
          <strong>{{ w.word }}</strong>
          <p class="meaning">{{ w.chinese_meaning }}</p>
        </div>
        <span class="badge">待复习</span>
      </div>
    </div>
    <div v-else class="empty">
      <p>没有需要复习的单词</p>
      <p class="sub">背单词时点"我会了"的单词会出现在这里</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getReviewWords } from '../api'

const router = useRouter()
const words = ref([])

function startReview() {
  if (words.value.length) {
    router.push('/study/' + words.value[0].book_id + '?mode=review')
  }
}

onMounted(async () => {
  const res = await getReviewWords()
  words.value = res.data
})
</script>

<style scoped>
.review { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
.page-header h1 { font-size: 18px; }
.page-desc { font-size: 12px; color: #999; margin-bottom: 16px; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; }
.word-list { display: flex; flex-direction: column; gap: 8px; }
.word-item { display: flex; justify-content: space-between; align-items: center; padding: 14px; background: #fffbe6; border: 1px solid #fff3c4; border-radius: 8px; cursor: pointer; }
.word-info strong { font-size: 15px; }
.word-info .meaning { font-size: 12px; color: #999; margin-top: 2px; }
.badge { background: #fff3c4; color: #b8860b; padding: 2px 10px; border-radius: 8px; font-size: 12px; flex-shrink: 0; }
.start-btn { display: block; width: 100%; padding: 14px; margin-top: 16px; background: #4a90d9; color: #fff; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }
.empty { text-align: center; padding: 60px 20px; }
.empty p { color: #ccc; font-size: 16px; }
.empty .sub { font-size: 13px; color: #ddd; margin-top: 6px; }
</style>