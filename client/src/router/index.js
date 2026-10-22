import { createRouter, createWebHistory } from 'vue-router'

import MainView from '@/views/MainView.vue'
import CategoriesView from '@/views/CategoriesView.vue'
import ManufacturersView from '@/views/ManufacturersView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  routes: [
    { path: '/', name: 'main', component: MainView },
    { path: '/categories', name: 'categories', component: CategoriesView },
    { path: '/manufacturers', name: 'manufacturers', component: ManufacturersView },
  ],
})

export default router
