<script setup>
import { ref, computed, onBeforeMount, watch } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const { isSuperuser, userName } = storeToRefs(useProfileStore())

const roleLabels = {
  0: 'Не определено',
  1: 'Клиент',
  2: 'Фармацевт',
  3: 'Администратор',
}

const profiles = ref([])
const users = ref([])
const branches = ref([])
const filters = ref({
  user: '',
  username: '',
  role: '',
  phone: '',
  pharmacy_branch: '',
})
const page = ref(1)
const total = ref(0)
const pagesCount = computed(() => Math.ceil(total.value / 12))
const stats = ref(null)
const loading = ref(false)
const itemToEdit = ref({})

function getParams(targetPage) {
  const params = { page: targetPage }
  if (filters.value.user) params.user = filters.value.user
  if (filters.value.username.trim()) params.username = filters.value.username.trim()
  if (filters.value.role !== '') params.role = filters.value.role
  if (filters.value.phone.trim()) params.phone = filters.value.phone.trim()
  if (filters.value.pharmacy_branch) params.pharmacy_branch = filters.value.pharmacy_branch
  return params
}

function resetFilters() {
  filters.value = { user: '', username: '', role: '', phone: '', pharmacy_branch: '' }
}

async function fetchSuperuserLists() {
  if (!isSuperuser.value) {
    users.value = []
    branches.value = []
    return
  }
  const [uRes, bRes] = await Promise.all([
    axios.get('/api/profile/users/'),
    axios.get('/api/branches/', { params: { page_size: 1000 } }),
  ])
  users.value = uRes.data
  branches.value = bRes.data.results
}

async function fetchItems(newPage = page.value) {
  page.value = newPage
  loading.value = true
  try {
    const params = getParams(newPage)
    const [list, summary] = await Promise.all([
      axios.get('/api/profiles/', { params }),
      isSuperuser.value ? axios.get('/api/profiles/stats/', { params }) : Promise.resolve(null),
    ])
    profiles.value = list.data.results
    total.value = list.data.count
    stats.value = summary?.data || null
  } finally {
    loading.value = false
  }
}

function onEdit(p) {
  itemToEdit.value = {
    id: p.id,
    user: p.user,
    role: p.role,
    phone: p.phone || '',
    pharmacy_branch: p.pharmacy_branch,
  }
}

async function onUpdate() {
  try {
    await axios.put(`/api/profiles/${itemToEdit.value.id}/`, { ...itemToEdit.value })
  } catch (err) {
    if (err.response?.status === 403) {
      notyf.error(err.response.data.detail || 'Вы двойную авторизацию не прошли')
      return
    }
    throw err
  }
  document.getElementById('closeEditProfileModal')?.click()
  notyf.success('Профиль обновлён')
  await fetchItems()
}

onBeforeMount(async () => {
  await Promise.all([fetchItems(1), fetchSuperuserLists()])
})
watch(isSuperuser, () => {
  fetchSuperuserLists()
  fetchItems(1)
})
watch(filters, () => fetchItems(1), { deep: true })
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">{{ isSuperuser ? 'Профили пользователей' : 'Мой профиль' }}</h1>
    </div>

    <div v-if="stats" class="row g-3 mb-3">
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Всего профилей</div>
          <div class="info-box-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Клиентов</div>
          <div class="info-box-value">{{ stats.clients }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Фармацевтов</div>
          <div class="info-box-value">{{ stats.pharmacists }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="info-box">
          <div class="info-box-label">Администраторов</div>
          <div class="info-box-value">{{ stats.admins }}</div>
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

    <div v-if="isSuperuser" class="card shadow-sm">
      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-bordered table-striped table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Логин</th>
                <th style="width: 170px">Роль</th>
                <th>Телефон</th>
                <th>Филиал</th>
                <th class="text-end" style="width: 90px">Действия</th>
              </tr>
              <tr>
                <th>
                  <input
                    v-model="filters.username"
                    class="form-control form-control-sm"
                    placeholder="Логин..."
                  />
                </th>
                <th>
                  <select v-model="filters.role" class="form-select form-select-sm">
                    <option value="">Все роли</option>
                    <option v-for="(label, val) in roleLabels" :key="val" :value="val">
                      {{ label }}
                    </option>
                  </select>
                </th>
                <th>
                  <input
                    v-model="filters.phone"
                    class="form-control form-control-sm"
                    placeholder="Телефон..."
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
              <tr v-else-if="!profiles.length">
                <td colspan="5" class="text-center text-muted py-4">Профили не найдены.</td>
              </tr>
              <tr v-for="p in profiles" :key="p.id">
                <td>{{ p.username || `Пользователь #${p.user}` }}</td>
                <td>{{ roleLabels[p.role] || p.role }}</td>
                <td>{{ p.phone || '—' }}</td>
                <td>{{ p.branch_address ? (p.branch_name ? `${p.branch_name} (${p.branch_address})` : p.branch_address) : '—' }}</td>
                <td class="text-end">
                  <button
                    class="btn btn-outline-primary btn-sm"
                    title="Изменить"
                    @click="onEdit(p)"
                    data-bs-toggle="modal"
                    data-bs-target="#editProfileModal"
                  >
                    <i class="bi bi-pencil"></i>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-else>
      <div v-if="loading" class="text-muted small mb-3">Загрузка данных...</div>
      <div v-for="p in profiles" :key="p.id" class="card shadow-sm mb-3" style="max-width: 560px">
        <div class="card-body p-0">
          <table class="table table-bordered mb-0">
            <tbody>
              <tr>
                <th class="table-light" style="width: 40%">Логин</th>
                <td>{{ userName }}</td>
              </tr>
              <tr>
                <th class="table-light">Роль</th>
                <td>{{ roleLabels[p.role] || p.role }}</td>
              </tr>
              <tr>
                <th class="table-light">Телефон</th>
                <td>{{ p.phone || 'Не указан' }}</td>
              </tr>
              <tr>
                <th class="table-light">Email</th>
                <td>{{ p.email || 'Не указан' }}</td>
              </tr>
              <tr>
                <th class="table-light">Филиал</th>
                <td>{{ p.branch_address || 'Не привязан' }}</td>
              </tr>
              <tr>
                <th class="table-light">Дата регистрации</th>
                <td>{{ p.date_joined ? new Date(p.date_joined).toLocaleDateString('ru-RU') : '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-if="isSuperuser && pagesCount > 1" class="d-flex justify-content-between align-items-center mt-3">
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

    <div v-if="isSuperuser" class="modal fade" id="editProfileModal" tabindex="-1">
      <div class="modal-dialog">
        <form class="modal-content" @submit.prevent="onUpdate">
          <div class="modal-header">
            <h5 class="modal-title">Редактирование профиля</h5>
            <button id="closeEditProfileModal" type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Роль</label>
              <select v-model="itemToEdit.role" class="form-select">
                <option v-for="(label, val) in roleLabels" :key="val" :value="Number(val)">
                  {{ label }}
                </option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Телефон</label>
              <input v-model="itemToEdit.phone" class="form-control" />
            </div>
            <div>
              <label class="form-label">Филиал</label>
              <select v-model="itemToEdit.pharmacy_branch" class="form-select">
                <option :value="null">Не привязан</option>
                <option v-for="b in branches" :key="b.id" :value="b.id">
                  {{ b.name ? `${b.name} (${b.address})` : b.address }}
                </option>
              </select>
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
