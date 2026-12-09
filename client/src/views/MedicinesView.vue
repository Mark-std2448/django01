<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser } = storeToRefs(useProfileStore())

const medicines = ref([])
const categories = ref([])
const manufacturers = ref([])
const filters = ref({ name: '', category: '', manufacturer: '' })
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const itemToAdd = ref({ name: '', category: null, manufacturer: null })
const itemToEdit = ref({})

const addPictureRef = ref(null)
const addImageUrl = ref(null)
const editPictureRef = ref(null)
const editImageUrl = ref(null)
const activeImageUrl = ref(null)

function onAddPictureChange() {
  const file = addPictureRef.value?.files?.[0]
  addImageUrl.value = file ? URL.createObjectURL(file) : null
}

function onEditPictureChange() {
  const file = editPictureRef.value?.files?.[0]
  editImageUrl.value = file ? URL.createObjectURL(file) : null
}

function getParams(targetPage) {
  const params = { page: targetPage }
  if (filters.value.name.trim()) params.name = filters.value.name.trim()
  if (filters.value.category) params.category = filters.value.category
  if (filters.value.manufacturer) params.manufacturer = filters.value.manufacturer
  return params
}

function resetFilters() {
  filters.value = { name: '', category: '', manufacturer: '' }
}

async function fetchDictionaries() {
  const [catRes, manRes] = await Promise.all([
    axios.get('/api/categories/', { params: { page_size: 1000 } }),
    axios.get('/api/manufacturers/', { params: { page_size: 1000 } }),
  ])
  categories.value = catRes.data.results
  manufacturers.value = manRes.data.results
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/medicines/', { params }),
      axios.get('/api/medicines/stats/', { params }),
    ])
    medicines.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
  } finally {
    loading.value = false
  }
}

async function onAdd() {
  const formData = new FormData()
  formData.set('name', itemToAdd.value.name)
  if (itemToAdd.value.category !== null) {
    formData.set('category', itemToAdd.value.category)
  }
  if (itemToAdd.value.manufacturer !== null) {
    formData.set('manufacturer', itemToAdd.value.manufacturer)
  }
  if (addPictureRef.value?.files?.[0]) {
    formData.append('picture', addPictureRef.value.files[0])
  }
  try {
    await axios.post('/api/medicines/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  itemToAdd.value = { name: '', category: null, manufacturer: null }
  if (addPictureRef.value) addPictureRef.value.value = ''
  addImageUrl.value = null
  document.getElementById('closeAddMedModal')?.click()
  notyf.success('Препарат добавлен')
  await fetchItems(1)
}

function onEdit(item) {
  itemToEdit.value = {
    id: item.id,
    name: item.name,
    category: item.category,
    manufacturer: item.manufacturer,
    picture: item.picture,
  }
  if (editPictureRef.value) editPictureRef.value.value = ''
  editImageUrl.value = null
}

async function onUpdate() {
  const formData = new FormData()
  formData.set('name', itemToEdit.value.name)
  formData.set('category', itemToEdit.value.category ?? '')
  formData.set('manufacturer', itemToEdit.value.manufacturer ?? '')
  if (editPictureRef.value?.files?.[0]) {
    formData.append('picture', editPictureRef.value.files[0])
  }
  try {
    await axios.put(`/api/medicines/${itemToEdit.value.id}/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (editPictureRef.value) editPictureRef.value.value = ''
  editImageUrl.value = null
  document.getElementById('closeEditMedModal')?.click()
  notyf.success('Препарат обновлён')
  await fetchItems()
}

async function onRemove(item) {
  if (!window.confirm(`Удалить препарат «${item.name}»?`)) return
  try {
    await axios.delete(`/api/medicines/${item.id}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (medicines.value.length === 1 && page.value > 1) page.value--
  notyf.success('Препарат удалён')
  await fetchItems()
}

onBeforeMount(async () => {
  await Promise.all([fetchDictionaries(), fetchItems(1)])
})
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Препараты</h1>
      <button
        v-if="isSuperuser"
        class="btn btn-primary btn-sm"
        data-bs-toggle="modal"
        data-bs-target="#addMedModal"
      >
        + Добавить препарат
      </button>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Всего препаратов</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Категорий</div>
          <div class="info-box-value">{{ stats.categories }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Производителей</div>
          <div class="info-box-value">{{ stats.manufacturers }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">С изображением</div>
          <div class="info-box-value">{{ stats.with_picture }}</div>
        </div>
      </div>
    </div>

    <div class="card shadow-sm mb-3">
      <div class="card-body py-2">
        <div class="row g-2 align-items-end">
          <div class="col-sm-6 col-md-4 col-lg-3">
            <label class="form-label small text-muted mb-1">Название</label>
            <input
              v-model="filters.name"
              type="text"
              class="form-control form-control-sm"
              placeholder="Поиск..."
            />
          </div>
          <div class="col-sm-6 col-md-4 col-lg-3">
            <label class="form-label small text-muted mb-1">Категория</label>
            <select v-model="filters.category" class="form-select form-select-sm">
              <option value="">Все категории</option>
              <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
            </select>
          </div>
          <div class="col-sm-6 col-md-4 col-lg-3">
            <label class="form-label small text-muted mb-1">Производитель</label>
            <select v-model="filters.manufacturer" class="form-select form-select-sm">
              <option value="">Все производители</option>
              <option v-for="m in manufacturers" :key="m.id" :value="m.id">{{ m.name }}</option>
            </select>
          </div>
          <div class="col-auto">
            <button type="button" class="btn btn-outline-secondary btn-sm" @click="resetFilters">
              Сбросить
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-muted small mb-3">Загрузка данных...</div>

    <div v-else-if="!medicines.length" class="card shadow-sm p-4 text-center text-muted">
      Препараты не найдены.
    </div>

    <div v-else class="row row-cols-1 row-cols-sm-2 row-cols-md-3 row-cols-lg-4 g-3">
      <div v-for="m in medicines" :key="m.id" class="col">
        <div class="card shadow-sm h-100 overflow-hidden">
          <img
            v-if="m.picture"
            :src="m.picture"
            class="photo-contain"
            :alt="m.name"
            @click="activeImageUrl = m.picture"
            data-bs-toggle="modal"
            data-bs-target="#medicineImageModal"
          />
          <div v-else class="photo-empty">Нет фото</div>
          <div class="card-body d-flex flex-column">
            <div class="mb-1">{{ m.name }}</div>
            <div class="small text-muted mb-2">
              <div v-if="m.category_name">Категория: {{ m.category_name }}</div>
              <div v-if="m.manufacturer_name">Производитель: {{ m.manufacturer_name }}</div>
            </div>
            <div v-if="isSuperuser" class="mt-auto d-flex justify-content-end gap-1">
              <button
                class="btn btn-outline-primary btn-sm"
                title="Изменить"
                @click="onEdit(m)"
                data-bs-toggle="modal"
                data-bs-target="#editMedModal"
              >
                <i class="bi bi-pencil"></i>
              </button>
              <button class="btn btn-outline-danger btn-sm" title="Удалить" @click="onRemove(m)">
                <i class="bi bi-x"></i>
              </button>
            </div>
          </div>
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

    <div v-if="isSuperuser" class="modal fade" id="addMedModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onAdd">
          <div class="modal-header">
            <h5 class="modal-title">Новый препарат</h5>
            <button id="closeAddMedModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToAdd.name" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Категория</label>
              <select v-model="itemToAdd.category" class="form-select" required>
                <option :value="null" disabled>Выберите категорию</option>
                <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Производитель</label>
              <select v-model="itemToAdd.manufacturer" class="form-select">
                <option :value="null">Без производителя</option>
                <option v-for="m in manufacturers" :key="m.id" :value="m.id">{{ m.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Изображение</label>
              <input
                ref="addPictureRef"
                type="file"
                accept="image/*"
                class="form-control"
                @change="onAddPictureChange"
              />
            </div>
            <div v-if="addImageUrl">
              <img
                :src="addImageUrl"
                class="img-thumbnail"
                style="max-height: 120px; cursor: pointer"
                alt="Превью"
                @click="activeImageUrl = addImageUrl"
                data-bs-toggle="modal"
                data-bs-target="#medicineImageModal"
              />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="submit" class="btn btn-primary">Добавить</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="isSuperuser" class="modal fade" id="editMedModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование препарата</h5>
            <button id="closeEditMedModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToEdit.name" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Категория</label>
              <select v-model="itemToEdit.category" class="form-select">
                <option :value="null">Без категории</option>
                <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Производитель</label>
              <select v-model="itemToEdit.manufacturer" class="form-select">
                <option :value="null">Без производителя</option>
                <option v-for="man in manufacturers" :key="man.id" :value="man.id">
                  {{ man.name }}
                </option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Новое изображение</label>
              <input
                ref="editPictureRef"
                type="file"
                accept="image/*"
                class="form-control"
                @change="onEditPictureChange"
              />
            </div>
            <div v-if="editImageUrl || itemToEdit.picture">
              <img
                :src="editImageUrl || itemToEdit.picture"
                class="img-thumbnail"
                style="max-height: 120px; cursor: pointer"
                alt="Превью"
                @click="activeImageUrl = editImageUrl || itemToEdit.picture"
                data-bs-toggle="modal"
                data-bs-target="#medicineImageModal"
              />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="submit" class="btn btn-primary">Сохранить</button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal fade" id="medicineImageModal" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content bg-dark text-white">
          <div class="modal-header border-secondary">
            <h5 class="modal-title">Просмотр изображения</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body text-center">
            <img
              :src="activeImageUrl"
              class="img-fluid rounded"
              style="max-height: 75vh; object-fit: contain"
              alt="Изображение препарата"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
