import { createRouter, createWebHistory } from 'vue-router'

import MainView from '@/views/MainView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import TOTPView from '@/views/TOTPView.vue'
import CategoriesView from '@/views/CategoriesView.vue'
import ManufacturersView from '@/views/ManufacturersView.vue'
import MedicinesView from '@/views/MedicinesView.vue'
import BranchesView from '@/views/BranchesView.vue'
import StocksView from '@/views/StocksView.vue'
import SalesView from '@/views/SalesView.vue'
import SaleItemsView from '@/views/SaleItemsView.vue'
import ProfilesView from '@/views/ProfilesView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  routes: [
    { path: '/', name: 'main', component: MainView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { path: '/totp', name: 'totp', component: TOTPView },
    { path: '/categories', name: 'categories', component: CategoriesView },
    { path: '/manufacturers', name: 'manufacturers', component: ManufacturersView },
    { path: '/medicines', name: 'medicines', component: MedicinesView },
    { path: '/branches', name: 'branches', component: BranchesView },
    { path: '/stocks', name: 'stocks', component: StocksView },
    { path: '/sales', name: 'sales', component: SalesView },
    { path: '/sale-items', name: 'sale-items', component: SaleItemsView },
    { path: '/profiles', name: 'profiles', component: ProfilesView },
  ],
})

export default router
