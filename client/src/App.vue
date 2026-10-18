<script setup>
import NavBar from '@/components/NavBar.vue'
</script>

<template>
  <NavBar />
  <main class="container pb-4">
    <router-view />
  </main>
</template>

<style>
body {
  background-color: #f4f6f9;
}
.pharmacy-nav {
  background-color: #243b53;
}
</style>
