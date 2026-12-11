<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser } = storeToRefs(useProfileStore())

const filters = ref({
  user: '',
  sale: '',
  medicine_name: '',
  quantity: '',
  price: '',
})
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const items = ref([])
const users = ref([])
const sales = ref([])
const medicines = ref([])
const itemToAdd = ref({ sale: null, medicine: null, quantity: 1, price: '0.00' })
const itemToEdit = ref({})

function getParams(targetPage) {
  const params = { page: targetPage }
  if (filters.value.user) params.user = filters.value.user
  if (String(filters.value.sale ?? '').trim()) params.sale = String(filters.value.sale).trim()
  if (filters.value.medicine_name.trim()) params.medicine_name = filters.value.medicine_name.trim()
  if (String(filters.value.quantity ?? '').trim()) params.quantity = String(filters.value.quantity).trim()
  if (String(filters.value.price ?? '').trim()) params.price = String(filters.value.price).trim()
  return params
}

function resetFilters() {
  filters.value = { user: '', sale: '', medicine_name: '', quantity: '', price: '' }
}

async function fetchUsers() {
  if (!isSuperuser.value) {
    users.value = []
    return
  }
  const r = await axios.get('/api/profile/users/')
  users.value = r.data
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/sale-items/', { params }),
      axios.get('/api/sale-items/stats/', { params }),
    ])
    items.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
  } finally {
    loading.value = false
  }
}

async function fetchDictionaries() {
  const [sRes, mRes] = await Promise.all([
    axios.get('/api/sales/', { params: { page_size: 1000 } }),
    axios.get('/api/medicines/', { params: { page_size: 1000 } }),
  ])
  sales.value = sRes.data.results
  medicines.value = mRes.data.results
}

async function onAdd() {
  try {
    await axios.post('/api/sale-items/', { ...itemToAdd.value })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  itemToAdd.value = { sale: null, medicine: null, quantity: 1, price: '0.00' }
  document.getElementById('closeAddSaleItemModal')?.click()
  notyf.success('Позиция добавлена')
  await fetchItems(1)
}

function onEdit(item) {
  itemToEdit.value = { ...item }
}

async function onUpdate() {
  try {
    await axios.put(`/api/sale-items/${itemToEdit.value.id}/`, {
      sale: itemToEdit.value.sale,
      medicine: itemToEdit.value.medicine,
      quantity: itemToEdit.value.quantity,
      price: itemToEdit.value.price,
    })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  document.getElementById('closeEditSaleItemModal')?.click()
  notyf.success('Позиция обновлена')
  await fetchItems()
}

async function onRemove(item) {
  if (!window.confirm('Удалить эту позицию из чека?')) return
  try {
    await axios.delete(`/api/sale-items/${item.id}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (items.value.length === 1 && page.value > 1) page.value--
  notyf.success('Позиция удалена')
  await fetchItems()
}

onBeforeMount(async () => {
  await Promise.all([fetchUsers(), fetchDictionaries(), fetchItems(1)])
})
watch(isSuperuser, fetchUsers)
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Позиции чеков</h1>
      <button
        v-if="isSuperuser"
        class="btn btn-primary btn-sm"
        data-bs-toggle="modal"
        data-bs-target="#addSaleItemModal"
      >
        + Добавить позицию
      </button>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-md-4">
        <div class="info-box">
          <div class="info-box-label">Позиций</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-md-4">
        <div class="info-box">
          <div class="info-box-label">Всего единиц</div>
          <div class="info-box-value">{{ stats.total_quantity }}</div>
        </div>
      </div>
      <div class="col-12 col-md-4">
        <div class="info-box">
          <div class="info-box-label">Общая сумма</div>
          <div class="info-box-value">{{ Number(stats.total_revenue).toFixed(2) }} ₽</div>
        </div>
      </div>
    </div>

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
                <th style="width: 110px">Чек</th>
                <th>Препарат</th>
                <th style="width: 130px">Кол-во</th>
                <th style="width: 130px">Цена</th>
                <th class="text-end" style="width: 110px">Действия</th>
              </tr>
              <tr>
                <th>
                  <input
                    v-model="filters.sale"
                    type="number"
                    class="form-control form-control-sm"
                    placeholder="№ чека"
                  />
                </th>
                <th>
                  <input
                    v-model="filters.medicine_name"
                    class="form-control form-control-sm"
                    placeholder="Препарат..."
                  />
                </th>
                <th>
                  <input
                    v-model="filters.quantity"
                    type="number"
                    class="form-control form-control-sm"
                    placeholder="Кол-во"
                  />
                </th>
                <th>
                  <input
                    v-model="filters.price"
                    type="number"
                    step="0.01"
                    class="form-control form-control-sm"
                    placeholder="Цена"
                  />
                </th>
                <th class="text-end">
                  <button type="button" class="btn btn-outline-secondary btn-sm" @click="resetFilters">
                    Сброс
                  </button>
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="loading">
                <td colspan="5" class="text-center text-muted py-4">Загрузка данных...</td>
              </tr>
              <tr v-else-if="!items.length">
                <td colspan="5" class="text-center text-muted py-4">Позиции не найдены.</td>
              </tr>
              <tr v-for="item in items" :key="item.id">
                <td>#{{ item.sale }}</td>
                <td>{{ item.medicine_name || `Препарат #${item.medicine}` }}</td>
                <td>{{ item.quantity }} шт.</td>
                <td>{{ item.price }} ₽</td>
                <td class="text-end">
                  <div v-if="isSuperuser" class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-primary"
                      title="Изменить"
                      @click="onEdit(item)"
                      data-bs-toggle="modal"
                      data-bs-target="#editSaleItemModal"
                    >
                      <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-outline-danger" title="Удалить" @click="onRemove(item)">
                      <i class="bi bi-x"></i>
                    </button>
                  </div>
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
        <button class="btn btn-outline-secondary" :disabled="page === 1" @click="fetchItems(page - 1)">
          Назад
        </button>
        <button
          class="btn btn-outline-secondary"
          :disabled="page === pagesCount"
          @click="fetchItems(page + 1)"
        >
          Вперёд
        </button>
      </div>
    </div>

    <div v-if="isSuperuser" class="modal fade" id="addSaleItemModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onAdd">
          <div class="modal-header">
            <h5 class="modal-title">Новая позиция в чеке</h5>
            <button id="closeAddSaleItemModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Чек</label>
              <select v-model="itemToAdd.sale" class="form-select" required>
                <option :value="null" disabled>Выберите чек</option>
                <option v-for="s in sales" :key="s.id" :value="s.id">Чек #{{ s.id }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Препарат</label>
              <select v-model="itemToAdd.medicine" class="form-select" required>
                <option :value="null" disabled>Выберите препарат</option>
                <option v-for="m in medicines" :key="m.id" :value="m.id">{{ m.name }}</option>
              </select>
            </div>
            <div class="row g-2">
              <div class="col-6">
                <label class="form-label">Количество</label>
                <input type="number" min="1" v-model="itemToAdd.quantity" class="form-control" required />
              </div>
              <div class="col-6">
                <label class="form-label">Цена, ₽</label>
                <input type="number" step="0.01" v-model="itemToAdd.price" class="form-control" required />
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="submit" class="btn btn-primary">Добавить</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="isSuperuser" class="modal fade" id="editSaleItemModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование позиции</h5>
            <button id="closeEditSaleItemModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Количество</label>
              <input type="number" min="1" v-model="itemToEdit.quantity" class="form-control" required />
            </div>
            <div>
              <label class="form-label">Цена, ₽</label>
              <input type="number" step="0.01" v-model="itemToEdit.price" class="form-control" required />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="submit" class="btn btn-primary">Сохранить</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
