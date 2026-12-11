<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser, isPharmacist } = storeToRefs(useProfileStore())
const canEdit = computed(() => isSuperuser.value || isPharmacist.value)

const stocks = ref([])
const medicines = ref([])
const branches = ref([])
const filters = ref({
  medicine_name: '',
  pharmacy_branch: '',
  price: '',
  quantity: '',
})
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const itemToAdd = ref({ medicine: null, pharmacy_branch: null, quantity: 0, price: '0.00' })
const itemToEdit = ref({})

function getParams(targetPage) {
  const params = { page: targetPage }
  if (filters.value.medicine_name.trim()) params.medicine_name = filters.value.medicine_name.trim()
  if (filters.value.pharmacy_branch) params.pharmacy_branch = filters.value.pharmacy_branch
  if (String(filters.value.price ?? '').trim()) params.price = String(filters.value.price).trim()
  if (String(filters.value.quantity ?? '').trim()) params.quantity = String(filters.value.quantity).trim()
  return params
}

function resetFilters() {
  filters.value = { medicine_name: '', pharmacy_branch: '', price: '', quantity: '' }
}

async function fetchDictionaries() {
  const bRes = await axios.get('/api/branches/', { params: { page_size: 1000 } })
  branches.value = bRes.data.results
  if (isSuperuser.value) {
    const mRes = await axios.get('/api/medicines/', { params: { page_size: 1000 } })
    medicines.value = mRes.data.results
  }
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/stocks/', { params }),
      axios.get('/api/stocks/stats/', { params }),
    ])
    stocks.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
  } finally {
    loading.value = false
  }
}

async function onAdd() {
  try {
    await axios.post('/api/stocks/', { ...itemToAdd.value })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  itemToAdd.value = { medicine: null, pharmacy_branch: null, quantity: 0, price: '0.00' }
  document.getElementById('closeAddStockModal')?.click()
  notyf.success('Остаток добавлен')
  await fetchItems(1)
}

function onEdit(item) {
  itemToEdit.value = { ...item }
}

async function onUpdate() {
  const payload = isSuperuser.value
    ? {
        medicine: itemToEdit.value.medicine,
        pharmacy_branch: itemToEdit.value.pharmacy_branch,
        quantity: itemToEdit.value.quantity,
        price: itemToEdit.value.price,
      }
    : {
        quantity: itemToEdit.value.quantity,
        price: itemToEdit.value.price,
      }

  try {
    await axios.patch(`/api/stocks/${itemToEdit.value.id}/`, payload)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  document.getElementById('closeEditStockModal')?.click()
  notyf.success('Остаток обновлён')
  await fetchItems()
}

async function onRemove(item) {
  if (!window.confirm('Удалить эту позицию со склада?')) return
  try {
    await axios.delete(`/api/stocks/${item.id}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (stocks.value.length === 1 && page.value > 1) page.value--
  notyf.success('Позиция удалена')
  await fetchItems()
}

onBeforeMount(async () => {
  await Promise.all([fetchDictionaries(), fetchItems(1)])
})
watch(isSuperuser, fetchDictionaries)
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">{{ canEdit ? 'Склад' : 'Наличие и цены' }}</h1>
      <div class="d-flex gap-2">
        <router-link v-if="canEdit" class="btn btn-outline-secondary btn-sm" to="/totp">
          Подтвердить TOTP
        </router-link>
        <button
          v-if="isSuperuser"
          class="btn btn-primary btn-sm"
          data-bs-toggle="modal"
          data-bs-target="#addStockModal"
        >
          + Добавить остаток
        </button>
      </div>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Позиций</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Всего единиц</div>
          <div class="info-box-value">{{ stats.total_quantity }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Нет в наличии</div>
          <div class="info-box-value">{{ stats.out_of_stock }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Средняя цена</div>
          <div class="info-box-value">
            {{ stats.average_price === null ? '—' : Number(stats.average_price).toFixed(2) + ' ₽' }}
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
                <th>Препарат</th>
                <th>Филиал</th>
                <th style="width: 130px">Цена</th>
                <th style="width: 130px">Остаток</th>
                <th class="text-end" style="width: 110px">Действия</th>
              </tr>
              <tr>
                <th>
                  <input
                    v-model="filters.medicine_name"
                    class="form-control form-control-sm"
                    placeholder="Препарат..."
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
                <th>
                  <input
                    v-model="filters.price"
                    type="number"
                    step="0.01"
                    class="form-control form-control-sm"
                    placeholder="Цена"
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
              <tr v-else-if="!stocks.length">
                <td colspan="5" class="text-center text-muted py-4">Остатки не найдены.</td>
              </tr>
              <tr v-for="s in stocks" :key="s.id">
                <td>{{ s.medicine_name || `Препарат #${s.medicine}` }}</td>
                <td>{{ s.branch_name ? `${s.branch_name} (${s.branch_address})` : s.branch_address }}</td>
                <td>{{ s.price }} ₽</td>
                <td>
                  <span class="badge" :class="s.quantity > 0 ? 'text-bg-primary' : 'text-bg-danger'">
                    {{ s.quantity }} шт.
                  </span>
                </td>
                <td class="text-end">
                  <div v-if="canEdit" class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-primary"
                      title="Изменить"
                      @click="onEdit(s)"
                      data-bs-toggle="modal"
                      data-bs-target="#editStockModal"
                    >
                      <i class="bi bi-pencil"></i>
                    </button>
                    <button
                      v-if="isSuperuser"
                      class="btn btn-outline-danger"
                      title="Удалить"
                      @click="onRemove(s)"
                    >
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

    <div v-if="isSuperuser" class="modal fade" id="addStockModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onAdd">
          <div class="modal-header">
            <h5 class="modal-title">Новый остаток на складе</h5>
            <button id="closeAddStockModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Препарат</label>
              <select v-model="itemToAdd.medicine" class="form-select" required>
                <option :value="null" disabled>Выберите препарат</option>
                <option v-for="m in medicines" :key="m.id" :value="m.id">{{ m.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Филиал</label>
              <select v-model="itemToAdd.pharmacy_branch" class="form-select" required>
                <option :value="null" disabled>Выберите филиал</option>
                <option v-for="b in branches" :key="b.id" :value="b.id">
                  {{ b.name ? `${b.name} (${b.address})` : b.address }}
                </option>
              </select>
            </div>
            <div class="row g-2">
              <div class="col-6">
                <label class="form-label">Количество</label>
                <input type="number" v-model="itemToAdd.quantity" class="form-control" required />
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

    <div v-if="canEdit" class="modal fade" id="editStockModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование остатка</h5>
            <button id="closeEditStockModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Количество</label>
              <input type="number" v-model="itemToEdit.quantity" class="form-control" required />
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
