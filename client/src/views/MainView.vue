<script setup>
import axios from 'axios'
import { ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const { isAuthenticated, isSuperuser, isPharmacist, isClient } = storeToRefs(profileStore)

const saleStats = ref(null)
const stockStats = ref(null)
const lastSale = ref(null)
const loading = ref(false)

async function loadSummary() {
  if (!isAuthenticated.value) return
  loading.value = true
  try {
    if (isSuperuser.value) {
      const [sRes, stRes] = await Promise.all([
        axios.get('/api/sales/stats/'),
        axios.get('/api/stocks/stats/'),
      ])
      saleStats.value = sRes.data
      stockStats.value = stRes.data
    } else if (isPharmacist.value) {
      const [sRes, stRes] = await Promise.all([
        axios.get('/api/sales/', { params: { page: 1 } }),
        axios.get('/api/stocks/stats/'),
      ])
      lastSale.value = sRes.data.results[0] || null
      stockStats.value = stRes.data
    } else {
      const sRes = await axios.get('/api/sales/', { params: { page: 1 } })
      lastSale.value = sRes.data.results[0] || null
    }
  } finally {
    loading.value = false
  }
}

watch(isAuthenticated, loadSummary, { immediate: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Главная</h1>
    </div>

    <template v-if="isAuthenticated">
      <div v-if="loading" class="card shadow-sm p-4">Загрузка данных...</div>

      <template v-else-if="isSuperuser">
        <div class="row g-3 mb-4">
          <div v-if="saleStats" class="col-6 col-lg-3">
            <div class="info-box">
              <div class="info-box-label">Всего чеков</div>
              <div class="info-box-value">{{ saleStats.total }}</div>
            </div>
          </div>
          <div v-if="saleStats" class="col-6 col-lg-3">
            <div class="info-box">
              <div class="info-box-label">Общая выручка</div>
              <div class="info-box-value">{{ Number(saleStats.total_revenue).toFixed(2) }} ₽</div>
            </div>
          </div>
          <div v-if="stockStats" class="col-6 col-lg-3">
            <div class="info-box">
              <div class="info-box-label">Позиций на складе</div>
              <div class="info-box-value">{{ stockStats.total }}</div>
            </div>
          </div>
          <div v-if="stockStats" class="col-6 col-lg-3">
            <div class="info-box">
              <div class="info-box-label">Нет в наличии</div>
              <div class="info-box-value">{{ stockStats.out_of_stock }}</div>
            </div>
          </div>
        </div>
      </template>

      <template v-else-if="isPharmacist">
        <div class="row g-3 mb-4">
          <div v-if="stockStats" class="col-md-4">
            <div class="info-box">
              <div class="info-box-label">Позиций на складах</div>
              <div class="info-box-value">{{ stockStats.total }}</div>
            </div>
          </div>
          <div v-if="stockStats" class="col-md-4">
            <div class="info-box">
              <div class="info-box-label">Закончились</div>
              <div class="info-box-value">{{ stockStats.out_of_stock }}</div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="info-box">
              <div class="info-box-label">Последний чек</div>
              <div class="info-box-value">
                {{ lastSale ? `№${lastSale.id} (${Number(lastSale.total_price).toFixed(2)} ₽)` : '—' }}
              </div>
            </div>
          </div>
        </div>
      </template>

      <template v-else>
        <div class="card shadow-sm p-4 mb-4">
          <h5 class="mb-2">Личный кабинет</h5>
          <p v-if="lastSale" class="mb-0">
            Последний чек: №{{ lastSale.id }} на сумму
            <strong>{{ Number(lastSale.total_price).toFixed(2) }} ₽</strong>
          </p>
          <p v-else class="mb-0 text-muted">Покупок пока нет.</p>
        </div>
      </template>

      <div class="d-flex flex-wrap gap-2">
        <router-link class="btn btn-primary" :to="isClient ? '/stocks' : '/sales'">
          {{ isClient ? 'Посмотреть наличие и цены' : 'Перейти к чекам' }}
        </router-link>
        <router-link v-if="!isClient" class="btn btn-outline-secondary" to="/stocks">
          Управление складом
        </router-link>
      </div>
    </template>

    <div v-else class="card shadow-sm p-4" style="max-width: 560px">
      <p class="mb-3">Войдите или зарегистрируйтесь для работы с информационной системой аптечной сети.</p>
      <div class="d-flex gap-2">
        <router-link class="btn btn-primary" to="/login">Войти</router-link>
        <router-link class="btn btn-outline-secondary" to="/register">Регистрация</router-link>
      </div>
    </div>
  </div>
</template>
