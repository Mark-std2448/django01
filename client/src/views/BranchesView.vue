<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser } = storeToRefs(useProfileStore())

const filters = ref({ name: '', address: '' })
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)

const branches = ref([])
const itemToAdd = ref({ name: '', address: '' })
const itemToEdit = ref({})

const addPhotosRef = ref(null)
const addPhotoPreviews = ref([])
const albumPhotosRef = ref(null)
const activeBranchId = ref(null)
const activePhotoIndex = ref(0)

const activeBranch = computed(
  () => branches.value.find(b => b.id === activeBranchId.value) || null
)
const activePhotos = computed(() => activeBranch.value?.photos || [])
const activePhoto = computed(() => activePhotos.value[activePhotoIndex.value] || null)

function getParams(targetPage) {
  const params = { page: targetPage }
  if (filters.value.name.trim()) params.name = filters.value.name.trim()
  if (filters.value.address.trim()) params.address = filters.value.address.trim()
  return params
}

function resetFilters() {
  filters.value = { name: '', address: '' }
}

function onAddPhotosChange() {
  const files = Array.from(addPhotosRef.value?.files || [])
  addPhotoPreviews.value = files.map(f => URL.createObjectURL(f))
}

function openAlbum(branch, index = 0) {
  activeBranchId.value = branch.id
  activePhotoIndex.value = index
  if (albumPhotosRef.value) albumPhotosRef.value.value = ''
}

function prevPhoto() {
  if (!activePhotos.value.length) return
  activePhotoIndex.value =
    (activePhotoIndex.value - 1 + activePhotos.value.length) % activePhotos.value.length
}

function nextPhoto() {
  if (!activePhotos.value.length) return
  activePhotoIndex.value = (activePhotoIndex.value + 1) % activePhotos.value.length
}

async function uploadBranchPhotos(branchId, files) {
  for (const file of files) {
    const formData = new FormData()
    formData.set('pharmacy_branch', branchId)
    formData.append('picture', file)
    await axios.post('/api/branch-photos/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  }
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/branches/', { params }),
      axios.get('/api/branches/stats/', { params }),
    ])
    branches.value = list.data.results
    total.value = list.data.count
    stats.value = summary.data
    if (activePhotoIndex.value >= activePhotos.value.length) {
      activePhotoIndex.value = Math.max(0, activePhotos.value.length - 1)
    }
  } finally {
    loading.value = false
  }
}

async function onAdd() {
  try {
    const res = await axios.post('/api/branches/', { ...itemToAdd.value })
    const files = Array.from(addPhotosRef.value?.files || [])
    if (files.length) {
      await uploadBranchPhotos(res.data.id, files)
    }
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  itemToAdd.value = { name: '', address: '' }
  if (addPhotosRef.value) addPhotosRef.value.value = ''
  addPhotoPreviews.value = []
  document.getElementById('closeAddBranchModal')?.click()
  notyf.success('Филиал добавлен')
  await fetchItems(1)
}

async function onAddAlbumPhotos() {
  if (!activeBranch.value) return
  const files = Array.from(albumPhotosRef.value?.files || [])
  if (!files.length) return
  try {
    await uploadBranchPhotos(activeBranch.value.id, files)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (albumPhotosRef.value) albumPhotosRef.value.value = ''
  notyf.success('Фотографии добавлены')
  await fetchItems()
}

async function onRemovePhoto(photoId) {
  if (!window.confirm('Удалить эту фотографию из альбома?')) return
  try {
    await axios.delete(`/api/branch-photos/${photoId}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  notyf.success('Фотография удалена')
  await fetchItems()
}

function onEdit(item) {
  itemToEdit.value = { id: item.id, name: item.name, address: item.address }
}

async function onUpdate() {
  try {
    await axios.put(`/api/branches/${itemToEdit.value.id}/`, { ...itemToEdit.value })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  document.getElementById('closeEditBranchModal')?.click()
  notyf.success('Филиал обновлён')
  await fetchItems()
}

async function onRemove(item) {
  if (!window.confirm(`Удалить филиал «${item.name || item.address}»?`)) return
  try {
    await axios.delete(`/api/branches/${item.id}/`)
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  if (branches.value.length === 1 && page.value > 1) page.value--
  notyf.success('Филиал удалён')
  await fetchItems()
}

onBeforeMount(() => fetchItems(1))
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Филиалы</h1>
      <button
        v-if="isSuperuser"
        class="btn btn-primary btn-sm"
        data-bs-toggle="modal"
        data-bs-target="#addBranchModal"
      >
        + Добавить филиал
      </button>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-md-4 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Всего филиалов</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-md-4 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">С фотографиями</div>
          <div class="info-box-value">{{ stats.with_photos }}</div>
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
              placeholder="Поиск по названию..."
            />
          </div>
          <div class="col-sm-6 col-md-4 col-lg-3">
            <label class="form-label small text-muted mb-1">Адрес</label>
            <input
              v-model="filters.address"
              type="text"
              class="form-control form-control-sm"
              placeholder="Поиск по адресу..."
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

    <div v-else-if="!branches.length" class="card shadow-sm p-4 text-center text-muted">
      Филиалы не найдены.
    </div>

    <div v-else class="row row-cols-1 row-cols-md-2 row-cols-lg-3 g-3">
      <div v-for="b in branches" :key="b.id" class="col">
        <div class="card shadow-sm h-100 overflow-hidden">
          <img
            v-if="b.photos?.length"
            :src="b.photos[0].picture"
            class="photo-cover"
            alt="Фото филиала"
            @click="openAlbum(b, 0)"
            data-bs-toggle="modal"
            data-bs-target="#branchAlbumModal"
          />
          <div v-else class="photo-empty">Нет фотографий</div>
          <div class="card-body d-flex flex-column">
            <div>{{ b.name || `Филиал #${b.id}` }}</div>
            <div class="text-muted small mb-3">{{ b.address }}</div>
            <div class="mt-auto d-flex justify-content-between align-items-center">
              <button
                class="btn btn-outline-secondary btn-sm"
                @click="openAlbum(b, 0)"
                data-bs-toggle="modal"
                data-bs-target="#branchAlbumModal"
              >
                Альбом ({{ b.photos?.length || 0 }})
              </button>
              <div v-if="isSuperuser" class="btn-group btn-group-sm">
                <button
                  class="btn btn-outline-primary"
                  title="Изменить"
                  @click="onEdit(b)"
                  data-bs-toggle="modal"
                  data-bs-target="#editBranchModal"
                >
                  <i class="bi bi-pencil"></i>
                </button>
                <button class="btn btn-outline-danger" title="Удалить" @click="onRemove(b)">
                  <i class="bi bi-x"></i>
                </button>
              </div>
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

    <div v-if="isSuperuser" class="modal fade" id="addBranchModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onAdd">
          <div class="modal-header">
            <h5 class="modal-title">Новый филиал</h5>
            <button id="closeAddBranchModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToAdd.name" class="form-control" placeholder="Аптека №1" />
            </div>
            <div class="mb-3">
              <label class="form-label">Адрес</label>
              <input v-model="itemToAdd.address" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Фотографии (альбом)</label>
              <input
                ref="addPhotosRef"
                type="file"
                accept="image/*"
                multiple
                class="form-control"
                @change="onAddPhotosChange"
              />
            </div>
            <div v-if="addPhotoPreviews.length" class="d-flex flex-wrap gap-2">
              <img
                v-for="(src, idx) in addPhotoPreviews"
                :key="idx"
                :src="src"
                class="img-thumbnail"
                style="width: 72px; height: 54px; object-fit: cover"
                alt="Превью"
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

    <div v-if="isSuperuser" class="modal fade" id="editBranchModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование филиала</h5>
            <button id="closeEditBranchModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Название</label>
              <input v-model="itemToEdit.name" class="form-control" />
            </div>
            <div>
              <label class="form-label">Адрес</label>
              <input v-model="itemToEdit.address" class="form-control" required />
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="submit" class="btn btn-primary">Сохранить</button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal fade" id="branchAlbumModal" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              Альбом: {{ activeBranch?.name || (activeBranch ? `Филиал #${activeBranch.id}` : '') }}
            </h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div v-if="activePhoto" class="text-center">
              <img
                :src="activePhoto.picture"
                class="img-fluid rounded border mb-3"
                style="max-height: 60vh; object-fit: contain"
                alt="Фотография филиала"
              />
              <div class="d-flex justify-content-between align-items-center mb-3">
                <button
                  class="btn btn-outline-secondary btn-sm"
                  :disabled="activePhotos.length < 2"
                  @click="prevPhoto"
                >
                  Назад
                </button>
                <span class="small text-muted">
                  {{ activePhotoIndex + 1 }} / {{ activePhotos.length }}
                </span>
                <div class="d-flex gap-2">
                  <button
                    v-if="isSuperuser"
                    class="btn btn-outline-danger btn-sm"
                    title="Удалить фото"
                    @click="onRemovePhoto(activePhoto.id)"
                  >
                    <i class="bi bi-x"></i>
                  </button>
                  <button
                    class="btn btn-outline-secondary btn-sm"
                    :disabled="activePhotos.length < 2"
                    @click="nextPhoto"
                  >
                    Вперёд
                  </button>
                </div>
              </div>
              <div class="d-flex flex-wrap justify-content-center gap-2">
                <img
                  v-for="(photo, idx) in activePhotos"
                  :key="photo.id"
                  :src="photo.picture"
                  class="img-thumbnail"
                  :class="{ 'border-primary border-2': idx === activePhotoIndex }"
                  style="width: 72px; height: 54px; object-fit: cover; cursor: pointer"
                  alt="Миниатюра"
                  @click="activePhotoIndex = idx"
                />
              </div>
            </div>
            <div v-else class="text-center text-muted py-4">Фотографий пока нет.</div>

            <form
              v-if="isSuperuser && activeBranch"
              class="row g-2 align-items-end border-top pt-3 mt-3"
              @submit.prevent="onAddAlbumPhotos"
            >
              <div class="col-md-9">
                <label class="form-label small text-muted mb-1">Добавить фото в альбом</label>
                <input
                  ref="albumPhotosRef"
                  type="file"
                  accept="image/*"
                  multiple
                  class="form-control"
                  required
                />
              </div>
              <div class="col-md-3">
                <button class="btn btn-primary w-100">Загрузить</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
