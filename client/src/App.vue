<script setup>
import NavBar from '@/components/NavBar.vue'
import useProfileStore from '@/stores/profileStore'
import { storeToRefs } from 'pinia'

const profileStore = useProfileStore()
const { isAuthenticated } = storeToRefs(profileStore)
</script>

<template>
  <div class="min-vh-100 d-flex flex-column">
    <NavBar />
    <main class="container flex-grow-1 pb-5">
      <router-view
        v-if="
          isAuthenticated ||
          $route.name === 'main' ||
          $route.name === 'login' ||
          $route.name === 'register'
        "
      />
      <div v-else class="card shadow-sm p-4 mx-auto mt-3" style="max-width: 520px">
        <p class="mb-3">Для просмотра данных необходимо войти в систему.</p>
        <div>
          <router-link class="btn btn-primary btn-sm" to="/login">Войти</router-link>
        </div>
      </div>
    </main>
    <footer class="border-top bg-white py-3 mt-auto">
      <div class="container text-center text-muted small">
        Информационная система «Аптечная сеть»
      </div>
    </footer>
  </div>
</template>

<style>
body {
  background-color: #f4f6f9;
  color: #212529;
}

.pharmacy-nav {
  background-color: #243b53;
}

.pharmacy-nav .nav-link {
  color: rgba(255, 255, 255, 0.85);
  border-radius: 6px;
  padding: 6px 10px;
}

.pharmacy-nav .nav-link:hover {
  color: #fff;
  background-color: rgba(255, 255, 255, 0.1);
}

.pharmacy-nav .nav-link.active {
  color: #fff;
  background-color: rgba(255, 255, 255, 0.2);
}

.section-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #dee2e6;
}

.section-title {
  font-size: 1.6rem;
  font-weight: 600;
  margin: 0;
  color: #1b2a41;
}

.info-box {
  background: #fff;
  border: 1px solid #dee2e6;
  border-left: 4px solid #3b5998;
  border-radius: 8px;
  padding: 12px 16px;
  height: 100%;
}

.info-box-label {
  font-size: 0.8rem;
  color: #6c757d;
  margin-bottom: 4px;
}

.info-box-value {
  font-size: 1.3rem;
  font-weight: 600;
  color: #1b2a41;
}

.photo-cover {
  width: 100%;
  height: 170px;
  object-fit: cover;
  display: block;
  cursor: pointer;
}

.photo-contain {
  width: 100%;
  height: 170px;
  object-fit: contain;
  padding: 10px;
  background-color: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
  cursor: pointer;
}

.photo-empty {
  width: 100%;
  height: 170px;
  background-color: #e9ecef;
  color: #6c757d;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
}
</style>
