<script setup>
import useProfileStore from '@/stores/profileStore'
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'

const profileStore = useProfileStore()
const router = useRouter()
const { isAuthenticated, userName, isSuperuser, isPharmacist, isClient } =
  storeToRefs(profileStore)

async function onLogoutButtonClick() {
  await profileStore.logout()
  await router.replace('/login')
}
</script>

<template>
  <nav class="navbar navbar-expand-xl navbar-dark pharmacy-nav mb-4 shadow-sm">
    <div class="container">
      <router-link class="navbar-brand fw-semibold" to="/">Аптека</router-link>
      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navbarNav"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav me-auto gap-1 small">
          <li class="nav-item">
            <router-link class="nav-link" exact-active-class="active" to="/">Главная</router-link>
          </li>

          <template v-if="isAuthenticated">
            <template v-if="isSuperuser">
              <li class="nav-item">
                <router-link class="nav-link" to="/categories">Категории</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/manufacturers">Производители</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/medicines">Препараты</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/branches">Филиалы</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/stocks">Склад</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/sales">Чеки</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/sale-items">Позиции</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/profiles">Профили</router-link>
              </li>
              <li class="nav-item">
                <a class="nav-link" href="/admin/" target="_blank">Админка</a>
              </li>
            </template>

            <template v-else-if="isPharmacist">
              <li class="nav-item">
                <router-link class="nav-link" to="/sales">Чеки</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/stocks">Склад</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/medicines">Препараты</router-link>
              </li>
            </template>

            <template v-else-if="isClient">
              <li class="nav-item">
                <router-link class="nav-link" to="/medicines">Препараты</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/stocks">Наличие</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/branches">Филиалы</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/sales">Мои чеки</router-link>
              </li>
            </template>

            <li v-if="!isSuperuser" class="nav-item">
              <router-link class="nav-link" to="/profiles">Профиль</router-link>
            </li>
            <li v-if="isSuperuser || isPharmacist" class="nav-item">
              <router-link class="nav-link" to="/totp">TOTP</router-link>
            </li>
          </template>
        </ul>

        <div class="d-flex align-items-center gap-2 text-light">
          <template v-if="isAuthenticated">
            <span class="small">{{ userName }}</span>
            <button class="btn btn-outline-light btn-sm" @click="onLogoutButtonClick">Выйти</button>
          </template>
          <template v-else>
            <router-link class="btn btn-outline-light btn-sm" to="/login">Войти</router-link>
          </template>
        </div>
      </div>
    </div>
  </nav>
</template>
