<script setup>
import axios from 'axios'
import { ref } from 'vue'
import { Notyf } from 'notyf'
import QrcodeVue from 'qrcode.vue'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const notyf = new Notyf({ position: { x: 'right', y: 'top' }, duration: 2500 })
const profileStore = useProfileStore()
const { totpActivated } = storeToRefs(profileStore)

const totpUrl = ref('')
const key = ref('')
const status = ref('')

async function onGenerateClick() {
  const r = await axios.post('/api/profile/refresh-totp/')
  totpUrl.value = r.data.url
  status.value = ''
  notyf.success('QR-код сгенерирован')
}

async function checkKey() {
  const r = await axios.post('/api/profile/validate-totp/', { key: key.value })
  await profileStore.fetchMe()
  if (r.data.status === 'ok') {
    status.value = 'Подтверждено (5 мин.)'
    notyf.success('Двойная авторизация подтверждена')
  } else {
    status.value = 'Неверный код'
    notyf.error('Неверный код')
  }
}
</script>

<template>
  <div>
    <div class="section-head">
      <h1 class="section-title">Двухфакторная аутентификация</h1>
    </div>

    <div class="card shadow-sm mx-auto" style="max-width: 460px">
      <div class="card-header bg-white fw-semibold text-center">Подтверждение TOTP</div>
      <div class="card-body text-center">
        <p class="text-muted small mb-2">
          Требуется для добавления, редактирования и удаления записей.
        </p>
        <p class="small mb-3">
          Текущий статус:
          <span class="badge" :class="totpActivated ? 'text-bg-success' : 'text-bg-secondary'">
            {{ totpActivated ? 'Активна' : 'Не подтверждена' }}
          </span>
        </p>
        <button type="button" class="btn btn-primary btn-sm mb-3" @click="onGenerateClick">
          Сгенерировать QR-код
        </button>

        <div v-if="totpUrl" class="d-flex justify-content-center mb-3">
          <QrcodeVue :size="210" :value="totpUrl" />
        </div>

        <form @submit.prevent="checkKey" class="row g-2 justify-content-center">
          <div class="col-auto">
            <input
              v-model="key"
              type="text"
              class="form-control"
              style="width: 170px"
              placeholder="Код из приложения"
              required
            />
          </div>
          <div class="col-auto">
            <button class="btn btn-success">Проверить</button>
          </div>
        </form>

        <p v-if="status" class="mt-3 mb-0 fw-semibold">{{ status }}</p>
      </div>
    </div>
  </div>
</template>
