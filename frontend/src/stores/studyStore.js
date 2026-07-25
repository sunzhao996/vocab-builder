import { defineStore } from 'pinia'
import { getStudyWord, updateProgress, getStats } from '../api'

export const useStudyStore = defineStore('study', {
  state: () => ({
    bookId: null,
    mode: 'normal',
    currentWord: null,
    offset: 0,
    wordList: [], // cached word list for review mode
    reviewIndex: 0,
    stats: null,
  }),
  actions: {
    async startStudy(bookId, mode = 'normal') {
      this.bookId = bookId
      this.mode = mode
      this.offset = 0
      this.reviewIndex = 0
      this.currentWord = null
      await this.fetchNextWord()
    },
    async fetchNextWord() {
      try {
        const res = await getStudyWord(this.bookId, this.mode, this.offset)
        this.currentWord = res.data
        this.offset++
      } catch {
        this.currentWord = null
      }
    },
    async markAs(wordId, status) {
      await updateProgress(wordId, status)
    },
    async fetchStats(bookId) {
      const res = await getStats(bookId)
      this.stats = res.data
    },
  },
})
