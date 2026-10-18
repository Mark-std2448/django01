<template>
  <nav class="navbar navbar-expand-lg navbar-dark pharmacy-nav mb-4">
    <div class="container">
      <router-link class="navbar-brand" to="/">Аптека</router-link>
      <ul class="navbar-nav me-auto">
        <li class="nav-item"><router-link class="nav-link" to="/categories">Категории</router-link></li>
        <li class="nav-item"><router-link class="nav-link" to="/manufacturers">Производители</router-link></li>
        <li class="nav-item"><router-link class="nav-link" to="/medicines">Препараты</router-link></li>
        <li class="nav-item"><router-link class="nav-link" to="/branches">Филиалы</router-link></li>
        <li class="nav-item"><router-link class="nav-link" to="/stocks">Склад</router-link></li>
        <li class="nav-item"><router-link class="nav-link" to="/sales">Чеки</router-link></li>
        <li class="nav-item"><a class="nav-link" href="/admin/" target="_blank">Админка</a></li>
      </ul>
    </div>
  </nav>
</template>
