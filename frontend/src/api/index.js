import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
})

export default api

export function getBooks() { return api.get('/books') }
export function createBook(name, description) { return api.post('/books', { name, description }) }
export function deleteBook(id) { return api.delete(`/books/${id}`) }
export function importWords(bookId, words) { return api.post(`/books/${bookId}/import`, { words }) }

export function getWords(bookId) { return api.get(`/books/${bookId}/words`) }
export function getStudyWord(bookId, mode, offset) { return api.get(`/books/${bookId}/words/study`, { params: { mode, offset } }) }
export function getWordDetail(wordId) { return api.get(`/words/${wordId}`) }

export function updateProgress(wordId, status) { return api.post(`/progress/${wordId}`, { status }) }
export function getReviewWords() { return api.get('/progress/review') }
export function getStats(bookId) { return api.get(`/progress/stats/${bookId}`) }

export function getDailyProgress() { return api.get('/progress/daily') }
// Difficult words
export function getDifficultWords() { return api.get('/difficult') }
export function addDifficultWord(wordId) { return api.post('/difficult/' + wordId) }
export function removeDifficultWord(wordId) { return api.delete('/difficult/' + wordId) }
export function getDifficultStudyWord() { return api.get('/difficult/study') }

export function resetProgress(wordId) { return api.delete('/progress/' + wordId) }

export function markLearned(wordId) { return api.post('/difficult/' + wordId + '/learned') }
