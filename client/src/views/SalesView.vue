<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser, pharmacyBranch } = storeToRefs(useProfileStore())

const activeTab = ref('history')
const sales = ref([])
const branches = ref([])
const users = ref([])
const branchStocks = ref([])
const filters = ref({
  user: '',
  id: '',
  username: '',
  pharmacy_branch: '',
  date: '',
})
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const selectedBranch = ref(null)
const selectedStockId = ref(null)
const currentQuantity = ref(1)
const cartItems = ref([])
const checkoutError = ref('')

function getParams(withPage = true) {
  const params = {}
  if (withPage) params.page = page.value
  if (filters.value.user) params.user = filters.value.user
  if (String(filters.value.id ?? '').trim()) params.id = String(filters.value.id).trim()
  if (isSuperuser.value && filters.value.username.trim()) {
    params.username = filters.value.username.trim()
  }
  if (filters.value.pharmacy_branch) params.pharmacy_branch = filters.value.pharmacy_branch
  if (filters.value.date) params.date = filters.value.date
  return params
}

function resetFilters() {
  filters.value = { user: '', id: '', username: '', pharmacy_branch: '', date: '' }
}

const excelUrl = computed(() => {
  const query = new URLSearchParams(getParams(false)).toString()
  return query ? `/api/sales/generate-excel/?${query}` : '/api/sales/generate-excel/'
})

const cartTotal = computed(() =>
  cartItems.value.reduce((sum, item) => sum + Number(item.price) * item.quantity, 0)
)

async function fetchUsers() {
  if (!isSuperuser.value) {
    users.value = []
    return
  }
  const r = await axios.get('/api/profile/users/')
  users.value = r.data
}

async function fetchBranches() {
  const r = await axios.get('/api/branches/', { params: { page_size: 1000 } })
  branches.value = r.data.results
  if (!selectedBranch.value) {
    selectedBranch.value = pharmacyBranch.value || branches.value[0]?.id || null
  }
}

async function fetchBranchStocks() {
  if (!selectedBranch.value) {
    branchStocks.value = []
    return
  }
  const r = await axios.get('/api/stocks/', {
    params: { pharmacy_branch: selectedBranch.value, page_size: 1000 },
  })
  branchStocks.value = r.data.results.filter(s => s.quantity > 0)
  selectedStockId.value = null
}

async function fetchSales(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(true)
    const [list, summary] = await Promise.all([
      axios.get('/api/sales/', { params }),
      axios.get('/api/sales/stats/', { params }),
    ])
    sales.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
  } finally {
    loading.value = false
  }
}

function onAddToCart() {
  const stock = branchStocks.value.find(s => s.id === selectedStockId.value)
  if (!stock) return
  const existing = cartItems.value.find(i => i.medicine === stock.medicine)
  if (existing) {
    existing.quantity += Number(currentQuantity.value)
  } else {
    cartItems.value.push({
      medicine: stock.medicine,
      medicine_name: stock.medicine_name,
      price: stock.price,
      quantity: Number(currentQuantity.value),
    })
  }
  selectedStockId.value = null
  currentQuantity.value = 1
}

function onRemoveFromCart(index) {
  cartItems.value.splice(index, 1)
}

async function onFinishSale() {
  checkoutError.value = ''
  if (!selectedBranch.value || !cartItems.value.length) return
  try {
    await axios.post('/api/sales/checkout/', {
      pharmacy_branch: selectedBranch.value,
      items: cartItems.value.map(i => ({ medicine: i.medicine, quantity: i.quantity })),
    })
    cartItems.value = []
    notyf.success('Чек успешно оформлен')
    await Promise.all([fetchSales(1), fetchBranchStocks()])
    activeTab.value = 'history'
  } catch (err) {
    const data = err.response?.data
    const raw = data?.items || data?.pharmacy_branch || data?.detail
    checkoutError.value = Array.isArray(raw) ? raw[0] : raw || 'Не удалось оформить чек.'
    notyf.error(checkoutError.value)
  }
}

async function onRemoveSale(saleId) {
  if (!window.confirm(`Удалить чек #${saleId}?`)) return
  try {
    await axios.delete(`/api/sales/${saleId}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (sales.value.length === 1 && page.value > 1) page.value--
  notyf.success('Чек удалён')
  await fetchSales()
}

watch(selectedBranch, () => {
  cartItems.value = []
  fetchBranchStocks()
})
watch(isSuperuser, fetchUsers)
watch(filters, () => fetchSales(1), { deep: true })

onBeforeMount(async () => {
  await Promise.all([fetchBranches(), fetchUsers()])
  await Promise.all([fetchSales(1), fetchBranchStocks()])
})
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">{{ isSuperuser ? 'Чеки' : 'Касса и чеки' }}</h1>
      <a v-if="isSuperuser" :href="excelUrl" class="btn btn-outline-success btn-sm">
        Скачать Excel
      </a>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Чеков</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Продано упаковок</div>
          <div class="info-box-value">{{ stats.total_items }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Выручка</div>
          <div class="info-box-value">{{ Number(stats.total_revenue).toFixed(2) }} ₽</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Средний чек</div>
          <div class="info-box-value">
            {{ stats.average_total === null ? '—' : Number(stats.average_total).toFixed(2) + ' ₽' }}
          </div>
        </div>
      </div>
    </div>

    <ul class="nav nav-tabs mb-3">
      <li class="nav-item">
        <button
          type="button"
          class="nav-link"
          :class="{ active: activeTab === 'history' }"
          @click="activeTab = 'history'"
        >
          История чеков
        </button>
      </li>
      <li class="nav-item">
        <button
          type="button"
          class="nav-link"
          :class="{ active: activeTab === 'cashier' }"
          @click="activeTab = 'cashier'"
        >
          Касса (новый чек)
          <span v-if="cartItems.length" class="badge text-bg-primary ms-1">{{ cartItems.length }}</span>
        </button>
      </li>
    </ul>

    <div v-if="activeTab === 'cashier'" class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-lg-6">
            <div class="mb-2">
              <label class="form-label small text-muted mb-1">Филиал аптеки</label>
              <select v-model="selectedBranch" class="form-select">
                <option v-for="b in branches" :key="b.id" :value="b.id">
                  {{ b.name ? `${b.name} (${b.address})` : b.address }}
                </option>
              </select>
            </div>
            <div class="mb-2">
              <label class="form-label small text-muted mb-1">Препарат в наличии</label>
              <select v-model="selectedStockId" class="form-select">
                <option :value="null" disabled>Выберите препарат...</option>
                <option v-for="s in branchStocks" :key="s.id" :value="s.id">
                  {{ s.medicine_name }} — {{ s.price }} ₽ (остаток: {{ s.quantity }})
                </option>
              </select>
            </div>
            <div class="row g-2 align-items-end">
              <div class="col-5">
                <label class="form-label small text-muted mb-1">Количество</label>
                <input type="number" min="1" v-model="currentQuantity" class="form-control" />
              </div>
              <div class="col-7">
                <button
                  type="button"
                  class="btn btn-outline-primary w-100"
                  :disabled="!selectedStockId"
                  @click="onAddToCart"
                >
                  Добавить позицию
                </button>
              </div>
            </div>
          </div>

          <div class="col-lg-6">
            <div class="small text-muted mb-1">Текущий чек</div>
            <div v-if="!cartItems.length" class="border rounded p-3 text-muted small bg-light">
              Позиции ещё не добавлены.
            </div>
            <div v-else>
              <table class="table table-sm table-bordered mb-2">
                <thead class="table-light">
                  <tr>
                    <th>Препарат</th>
                    <th style="width: 75px">Кол-во</th>
                    <th style="width: 95px">Цена</th>
                    <th style="width: 44px"></th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(item, index) in cartItems" :key="item.medicine">
                    <td>{{ item.medicine_name }}</td>
                    <td>{{ item.quantity }}</td>
                    <td>{{ item.price }} ₽</td>
                    <td class="text-center">
                      <button
                        type="button"
                        class="btn btn-outline-danger btn-sm py-0 px-1"
                        @click="onRemoveFromCart(index)"
                      >
                        <i class="bi bi-x"></i>
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div v-if="checkoutError" class="alert alert-danger py-2 small mb-2">{{ checkoutError }}</div>
              <button class="btn btn-primary w-100" @click="onFinishSale">
                Пробить чек на {{ cartTotal.toFixed(2) }} ₽
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else>
      <div v-if="isSuperuser" class="card shadow-sm mb-3">
        <div class="card-body py-2">
          <div class="row align-items-center g-2">
            <div class="col-auto">
              <label class="col-form-label col-form-label-sm fw-semibold">Пользователь:</label>
            </div>
            <div class="col-sm-6 col-md-4 col-lg-3">
              <select v-model="filters.user" class="form-select form-select-sm">
                <option value="">Все пользователи</option>
                <option v-for="u in users" :key="u.id" :value="u.id">{{ u.username }}</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body p-0">
          <div class="table-responsive">
            <table class="table table-bordered table-striped table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th style="width: 90px">№</th>
                  <th style="width: 170px">Дата</th>
                  <th>Пользователь</th>
                  <th>Филиал</th>
                  <th>Состав чека</th>
                  <th style="width: 120px">Сумма</th>
                  <th class="text-end" style="width: 90px">Действия</th>
                </tr>
                <tr>
                  <th>
                    <input
                      v-model="filters.id"
                      type="number"
                      class="form-control form-control-sm"
                      placeholder="№"
                    />
                  </th>
                  <th>
                    <input
                      v-model="filters.date"
                      type="date"
                      class="form-control form-control-sm"
                    />
                  </th>
                  <th>
                    <input
                      v-if="isSuperuser"
                      v-model="filters.username"
                      class="form-control form-control-sm"
                      placeholder="Логин..."
                    />
                  </th>
                  <th>
                    <select v-model="filters.pharmacy_branch" class="form-select form-select-sm">
                      <option value="">Все филиалы</option>
                      <option v-for="b in branches" :key="b.id" :value="b.id">
                        {{ b.name ? `${b.name} (${b.address})` : b.address }}
                      </option>
                    </select>
                  </th>
                  <th></th>
                  <th></th>
                  <th class="text-end">
                    <button type="button" class="btn btn-outline-secondary btn-sm" @click="resetFilters">
                      Сброс
                    </button>
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="loading">
                  <td colspan="7" class="text-center text-muted py-4">Загрузка данных...</td>
                </tr>
                <tr v-else-if="!sales.length">
                  <td colspan="7" class="text-center text-muted py-4">Чеков пока нет.</td>
                </tr>
                <tr v-for="s in sales" :key="s.id">
                  <td>#{{ s.id }}</td>
                  <td class="small">{{ new Date(s.date).toLocaleString('ru-RU') }}</td>
                  <td>{{ s.username || `#${s.user}` }}</td>
                  <td class="small">
                    {{ s.branch_address ? (s.branch_name ? `${s.branch_name} (${s.branch_address})` : s.branch_address) : '—' }}
                  </td>
                  <td class="small">
                    <ul v-if="s.sale_items?.length" class="mb-0 ps-3">
                      <li v-for="item in s.sale_items" :key="item.id">
                        {{ item.medicine_name }} × {{ item.quantity }} ({{ item.price }} ₽)
                      </li>
                    </ul>
                    <span v-else class="text-muted">—</span>
                  </td>
                  <td>{{ Number(s.total_price).toFixed(2) }} ₽</td>
                  <td class="text-end">
                    <button
                      v-if="isSuperuser"
                      class="btn btn-outline-danger btn-sm"
                      title="Удалить"
                      @click="onRemoveSale(s.id)"
                    >
                      <i class="bi bi-x"></i>
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div v-if="pagesCount > 1" class="d-flex justify-content-between align-items-center mt-3">
        <span class="small text-muted">Страница {{ page }} из {{ pagesCount }}</span>
        <div class="btn-group btn-group-sm">
          <button class="btn btn-outline-secondary" :disabled="page === 1" @click="fetchSales(page - 1)">
            Назад
          </button>
          <button
            class="btn btn-outline-secondary"
            :disabled="page === pagesCount"
            @click="fetchSales(page + 1)"
          >
            Вперёд
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
