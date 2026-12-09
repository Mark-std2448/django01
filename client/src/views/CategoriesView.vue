<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser } = storeToRefs(useProfileStore())

const filters = ref({ name: '' })
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const categories = ref([])
const itemToAdd = ref({ name: '' })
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
  return params
}

function resetFilters() {
  filters.value = { name: '' }
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/categories/', { params }),
      axios.get('/api/categories/stats/', { params }),
    ])
    categories.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
  } finally {
    loading.value = false
  }
}

async function onAdd() {
  const formData = new FormData()
  formData.set('name', itemToAdd.value.name)
  if (addPictureRef.value?.files?.[0]) {
    formData.append('picture', addPictureRef.value.files[0])
  }
  try {
    await axios.post('/api/categories/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  itemToAdd.value = { name: '' }
  if (addPictureRef.value) addPictureRef.value.value = ''
  addImageUrl.value = null
  document.getElementById('closeAddCatModal')?.click()
  notyf.success('Категория добавлена')
  await fetchItems(1)
}

function onEdit(item) {
  itemToEdit.value = { ...item }
  if (editPictureRef.value) editPictureRef.value.value = ''
  editImageUrl.value = null
}

async function onUpdate() {
  const formData = new FormData()
  formData.set('name', itemToEdit.value.name)
  if (editPictureRef.value?.files?.[0]) {
    formData.append('picture', editPictureRef.value.files[0])
  }
  try {
    await axios.put(`/api/categories/${itemToEdit.value.id}/`, formData, {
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
  document.getElementById('closeEditCatModal')?.click()
  notyf.success('Категория обновлена')
  await fetchItems()
}

async function onRemove(item) {
  if (!window.confirm(`Удалить категорию «${item.name}»?`)) return
  try {
    await axios.delete(`/api/categories/${item.id}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (categories.value.length === 1 && page.value > 1) page.value--
  notyf.success('Категория удалена')
  await fetchItems()
}

onBeforeMount(() => fetchItems(1))
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Категории</h1>
      <button
        v-if="isSuperuser"
        class="btn btn-primary btn-sm"
        data-bs-toggle="modal"
        data-bs-target="#addCatModal"
      >
        + Добавить категорию
      </button>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-md-4 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Всего категорий</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-md-4 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">С изображением</div>
          <div class="info-box-value">{{ stats.with_picture }}</div>
        </div>
      </div>
    </div>

    <div class="card shadow-sm mb-3">
      <div class="card-body py-2">
        <div class="row g-2 align-items-end">
          <div class="col-sm-6 col-md-4">
            <label class="form-label small text-muted mb-1">Название</label>
            <input
              v-model="filters.name"
              type="text"
              class="form-control form-control-sm"
              placeholder="Поиск по названию..."
            />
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

    <div v-else-if="!categories.length" class="card shadow-sm p-4 text-center text-muted">
      Категории не найдены.
    </div>

    <div v-else class="row row-cols-1 row-cols-sm-2 row-cols-md-3 row-cols-lg-4 g-3">
      <div v-for="c in categories" :key="c.id" class="col">
        <div class="card shadow-sm h-100 overflow-hidden">
          <img
            v-if="c.picture"
            :src="c.picture"
            class="photo-contain"
            :alt="c.name"
            @click="activeImageUrl = c.picture"
            data-bs-toggle="modal"
            data-bs-target="#categoryImageModal"
          />
          <div v-else class="photo-empty">Нет фото</div>
          <div class="card-body d-flex justify-content-between align-items-center gap-2">
            <span>{{ c.name }}</span>
            <div v-if="isSuperuser" class="btn-group btn-group-sm">
              <button
                class="btn btn-outline-primary"
                title="Изменить"
                @click="onEdit(c)"
                data-bs-toggle="modal"
                data-bs-target="#editCatModal"
              >
                <i class="bi bi-pencil"></i>
              </button>
              <button class="btn btn-outline-danger" title="Удалить" @click="onRemove(c)">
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

    <div v-if="isSuperuser" class="modal fade" id="addCatModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onAdd">
          <div class="modal-header">
            <h5 class="modal-title">Новая категория</h5>
            <button id="closeAddCatModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToAdd.name" class="form-control" required />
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
                data-bs-target="#categoryImageModal"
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

    <div v-if="isSuperuser" class="modal fade" id="editCatModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование категории</h5>
            <button id="closeEditCatModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToEdit.name" class="form-control" required />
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
                data-bs-target="#categoryImageModal"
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

    <div class="modal fade" id="categoryImageModal" tabindex="-1">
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
              alt="Изображение категории"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
