import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Home', component: () => import('../views/Home.vue') },
  { path: '/study/:bookId', name: 'Study', component: () => import('../views/Study.vue'), props: true },
  { path: '/word/:wordId', name: 'WordDetail', component: () => import('../views/WordDetail.vue'), props: true },
  { path: '/review', name: 'Review', component: () => import('../views/Review.vue') },
  { path: '/difficult', name: 'Difficult', component: () => import('../views/DifficultWords.vue') },
  { path: '/difficult-study', name: 'DifficultStudy', component: () => import('../views/DifficultStudy.vue') },
  { path: '/books', name: 'Books', component: () => import('../views/Books.vue') },
  { path: '/browse/:bookId', name: 'Browse', component: () => import('../views/Browse.vue'), props: true },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router