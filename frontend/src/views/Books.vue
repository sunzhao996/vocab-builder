<template>
  <div class="books">
    <header class="page-header">
      <h1>单词书管理</h1>
      <button @click="$router.push('/')" class="back-btn">← 返回</button>
    </header>

    <div class="create-form">
      <input v-model="newName" placeholder="单词书名，如 考研词汇2025" class="input" />
      <input v-model="newDesc" placeholder="描述（可选）" class="input" />
      <button @click="handleCreate" class="btn-primary">新建单词书</button>
    </div>

    <div class="book-list">
      <div v-for="book in books" :key="book.id" class="book-card">
        <div>
          <strong>{{ book.name }}</strong>
          <p class="meta">{{ book.total_words }} 个单词</p>
        </div>
        <div class="card-actions">
          <button @click="showImport(book)" class="btn-sm">导入单词</button>
          <button @click="handleDelete(book.id)" class="btn-sm btn-danger">删除</button>
        </div>
      </div>
    </div>

    <div v-if="importing" class="modal-overlay" @click.self="importing = false">
      <div class="modal">
        <h3>导入单词 - {{ importBook?.name }}</h3>
        <textarea v-model="importText" rows="8" placeholder="每行一个单词&#10;repertoire&#10;ambiguity&#10;circumvent"></textarea>
        <button @click="handleImport" class="btn-primary" :disabled="importing">
          {{ importing ? '导入中...' : '开始导入' }}
        </button>
        <p v-if="importResult" class="result">{{ importResult }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getBooks, createBook, deleteBook, importWords } from '../api'

const books = ref([])
const newName = ref('')
const newDesc = ref('')
const importing = ref(false)
const importBook = ref(null)
const importText = ref('')
const importResult = ref('')

async function handleCreate() {
  if (!newName.value) return
  await createBook(newName.value, newDesc.value)
  newName.value = ''
  newDesc.value = ''
  await loadBooks()
}

function showImport(book) {
  importBook.value = book
  importText.value = ''
  importResult.value = ''
  importing.value = true
}

async function handleImport() {
  if (!importText.value.trim()) return
  const words = importText.value.split('\n').filter(w => w.trim())
  importResult.value = `正在导入 ${words.length} 个单词...`
  const res = await importWords(importBook.value.id, words)
  importResult.value = `导入完成：成功 ${res.data.imported} 个`
  await loadBooks()
}

async function handleDelete(id) {
  if (!confirm('确认删除？')) return
  await deleteBook(id)
  await loadBooks()
}

async function loadBooks() {
  const res = await getBooks()
  books.value = res.data
}

onMounted(loadBooks)
</script>

<style scoped>
.books { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h1 { font-size: 18px; }
.back-btn { background: none; border: none; color: #4a90d9; font-size: 14px; cursor: pointer; }
.create-form { display: flex; flex-direction: column; gap: 8px; margin-bottom: 20px; }
.input { padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
.btn-primary { padding: 10px; background: #4a90d9; color: #fff; border: none; border-radius: 6px; cursor: pointer; }
.book-list { display: flex; flex-direction: column; gap: 8px; }
.book-card { display: flex; justify-content: space-between; align-items: center; padding: 14px; background: #f8f9fa; border-radius: 8px; }
.meta { font-size: 12px; color: #999; margin-top: 2px; }
.card-actions { display: flex; gap: 6px; }
.btn-sm { padding: 6px 12px; background: #4a90d9; color: #fff; border: none; border-radius: 4px; cursor: pointer; font-size: 12px; }
.btn-danger { background: #e74c3c; }
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { background: #fff; padding: 20px; border-radius: 12px; width: 90%; max-width: 420px; }
.modal h3 { margin-bottom: 12px; }
.modal textarea { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 6px; margin-bottom: 12px; font-size: 14px; }
.result { margin-top: 8px; font-size: 13px; color: #4a90d9; }
</style>
