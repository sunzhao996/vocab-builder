import { defineStore } from 'pinia'
import { getWords, getBooks } from '../api'

export const useWordStore = defineStore('words', {
  state: () => ({
    books: [],
    currentWords: [],
  }),
  actions: {
    async fetchBooks() {
      const res = await getBooks()
      this.books = res.data
    },
    async fetchWords(bookId) {
      const res = await getWords(bookId)
      this.currentWords = res.data
    },
  },
})
