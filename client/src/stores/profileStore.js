import { defineStore } from 'pinia'
import { computed, onBeforeMount, ref } from 'vue'
import axios from 'axios'
import Cookies from 'js-cookie'

const useProfileStore = defineStore('profileStore', () => {
  const isAuthenticated = ref(false)
  const userName = ref(null)
  const userId = ref(null)
  const isSuperuser = ref(false)
  const role = ref(0)
  const pharmacyBranch = ref(null)
  const totpActivated = ref(false)

  const isPharmacist = computed(() => !isSuperuser.value && role.value === 2)
  const isClient = computed(() => !isSuperuser.value && role.value !== 2)

  async function fetchMe() {
    const r = await axios.get('/api/profile/me/')
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken')

    isAuthenticated.value = Boolean(r.data.is_authenticated)
    userName.value = r.data.is_authenticated ? r.data.username : null
    userId.value = r.data.is_authenticated ? r.data.id : null
    isSuperuser.value = r.data.is_authenticated ? Boolean(r.data.is_superuser) : false
    role.value = r.data.is_authenticated ? r.data.role : 0
    pharmacyBranch.value = r.data.is_authenticated ? r.data.pharmacy_branch : null
    totpActivated.value = r.data.is_authenticated ? Boolean(r.data.totp_activated) : false
  }

  async function login(username, password) {
    await axios.post('/api/profile/login/', {
      username: username,
      password: password,
    })
    await fetchMe()
  }

  async function register(username, password) {
    await axios.post('/api/profile/register/', {
      username: username,
      password: password,
    })
    await fetchMe()
  }

  async function logout() {
    await axios.post('/api/profile/logout/')
    await fetchMe()
  }

  onBeforeMount(() => {
    fetchMe()
  })

  return {
    isAuthenticated,
    userName,
    userId,
    isSuperuser,
    role,
    pharmacyBranch,
    totpActivated,
    isPharmacist,
    isClient,

    fetchMe,
    login,
    register,
    logout,
  }
})

export default useProfileStore
