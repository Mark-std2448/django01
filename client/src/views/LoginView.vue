<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const router = useRouter()

const username = ref('')
const password = ref('')
const errorMessage = ref('')

async function onLoginClick() {
  errorMessage.value = ''
  try {
    await profileStore.login(username.value, password.value)
    await router.push('/')
  } catch {
    errorMessage.value = 'Неверный логин или пароль.'
  }
}
</script>

<template>
  <div class="row justify-content-center mt-4">
    <div class="col-md-5 col-lg-4">
      <div class="card shadow-sm">
        <div class="card-header bg-white">
          <h1 class="h5 mb-0">Вход в систему</h1>
        </div>
        <div class="card-body">
          <form @submit.prevent.stop="onLoginClick">
            <div class="mb-3">
              <label class="form-label">Логин</label>
              <input v-model="username" required type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label">Пароль</label>
              <input v-model="password" required type="password" class="form-control" />
            </div>
            <button class="btn btn-primary w-100">Войти</button>
            <div v-if="errorMessage" class="alert alert-danger py-2 mt-3 mb-0 small">
              {{ errorMessage }}
            </div>
          </form>
          <hr />
          <div class="text-center small">
            Нет аккаунта? <router-link to="/register">Регистрация</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
