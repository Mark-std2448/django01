<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser } = storeToRefs(useProfileStore())

const filters = ref({ name: '', country: '' })
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const manufacturers = ref([])
const itemToAdd = ref({ name: '', country: '' })
const itemToEdit = ref({})

function getParams(targetPage) {
  const params = { page: targetPage }
  if (filters.value.name.trim()) params.name = filters.value.name.trim()
  if (filters.value.country.trim()) params.country = filters.value.country.trim()
  return params
}

function resetFilters() {
  filters.value = { name: '', country: '' }
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/manufacturers/', { params }),
      axios.get('/api/manufacturers/stats/', { params }),
    ])
    manufacturers.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
  } finally {
    loading.value = false
  }
}

async function onAdd() {
  try {
    await axios.post('/api/manufacturers/', { ...itemToAdd.value })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  itemToAdd.value = { name: '', country: '' }
  document.getElementById('closeAddManModal')?.click()
  notyf.success('Производитель добавлен')
  await fetchItems(1)
}

function onEdit(item) {
  itemToEdit.value = { ...item }
}

async function onUpdate() {
  try {
    await axios.put(`/api/manufacturers/${itemToEdit.value.id}/`, { ...itemToEdit.value })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  document.getElementById('closeEditManModal')?.click()
  notyf.success('Производитель обновлён')
  await fetchItems()
}

async function onRemove(item) {
  if (!window.confirm(`Удалить производителя «${item.name}»?`)) return
  try {
    await axios.delete(`/api/manufacturers/${item.id}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (manufacturers.value.length === 1 && page.value > 1) page.value--
  notyf.success('Производитель удалён')
  await fetchItems()
}

onBeforeMount(() => fetchItems(1))
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Производители</h1>
      <button
        v-if="isSuperuser"
        class="btn btn-primary btn-sm"
        data-bs-toggle="modal"
        data-bs-target="#addManModal"
      >
        + Добавить производителя
      </button>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-md-4 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Всего производителей</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-md-4 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Стран</div>
          <div class="info-box-value">{{ stats.countries }}</div>
        </div>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-bordered table-striped table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Название</th>
                <th>Страна</th>
                <th class="text-end" style="width: 110px">Действия</th>
              </tr>
              <tr>
                <th>
                  <input
                    v-model="filters.name"
                    class="form-control form-control-sm"
                    placeholder="Название..."
                  />
                </th>
                <th>
                  <input
                    v-model="filters.country"
                    class="form-control form-control-sm"
                    placeholder="Страна..."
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
                <td colspan="3" class="text-center text-muted py-4">Загрузка данных...</td>
              </tr>
              <tr v-else-if="!manufacturers.length">
                <td colspan="3" class="text-center text-muted py-4">Производители не найдены.</td>
              </tr>
              <tr v-for="m in manufacturers" :key="m.id">
                <td>{{ m.name }}</td>
                <td>{{ m.country || '—' }}</td>
                <td class="text-end">
                  <div v-if="isSuperuser" class="btn-group btn-group-sm">
                    <button
                      class="btn btn-outline-primary"
                      title="Изменить"
                      @click="onEdit(m)"
                      data-bs-toggle="modal"
                      data-bs-target="#editManModal"
                    >
                      <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-outline-danger" title="Удалить" @click="onRemove(m)">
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

    <div v-if="isSuperuser" class="modal fade" id="addManModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onAdd">
          <div class="modal-header">
            <h5 class="modal-title">Новый производитель</h5>
            <button id="closeAddManModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToAdd.name" class="form-control" required />
            </div>
            <div>
              <label class="form-label">Страна</label>
              <input v-model="itemToAdd.country" class="form-control" />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="submit" class="btn btn-primary">Добавить</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="isSuperuser" class="modal fade" id="editManModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование производителя</h5>
            <button id="closeEditManModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToEdit.name" class="form-control" required />
            </div>
            <div>
              <label class="form-label">Страна</label>
              <input v-model="itemToEdit.country" class="form-control" />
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
