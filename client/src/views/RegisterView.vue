<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const router = useRouter()

const username = ref('')
const password = ref('')
const errorMessage = ref('')
const loading = ref(false)

async function onRegisterClick() {
  if (loading.value) return
  loading.value = true
  errorMessage.value = ''
  try {
    await profileStore.register(username.value, password.value)
    await router.push('/')
  } catch (err) {
    const resp = err.response?.data
    errorMessage.value = resp?.username?.[0] || resp?.password?.[0] || 'Ошибка регистрации.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="row justify-content-center mt-4">
    <div class="col-md-5 col-lg-4">
      <div class="card shadow-sm">
        <div class="card-header bg-white">
          <h1 class="h5 mb-0">Регистрация</h1>
        </div>
        <div class="card-body">
          <form @submit.prevent.stop="onRegisterClick">
            <div class="mb-3">
              <label class="form-label">Логин</label>
              <input v-model="username" required type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label">Пароль</label>
              <input v-model="password" required type="password" class="form-control" />
            </div>
            <button class="btn btn-primary w-100" :disabled="loading">Зарегистрироваться</button>
            <div v-if="errorMessage" class="alert alert-danger py-2 mt-3 mb-0 small">
              {{ errorMessage }}
            </div>
          </form>
          <hr />
          <div class="text-center small">
            Уже есть аккаунт? <router-link to="/login">Войти</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
