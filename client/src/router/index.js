import { createRouter, createWebHistory } from 'vue-router'

import MainView from '@/views/MainView.vue'
import CategoriesView from '@/views/CategoriesView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  routes: [
    { path: '/', name: 'main', component: MainView },
    { path: '/categories', name: 'categories', component: CategoriesView },
  ],
})

export default router
