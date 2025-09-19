import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import store from './store'
import Toast from 'vue-toastification'
import 'vue-toastification/dist/index.css'
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'

// Create Vue app
const app = createApp(App)

// Configure toast notifications
const toastOptions = {
  position: 'top-right',
  timeout: 5000,
  closeOnClick: true,
  pauseOnFocusLoss: true,
  pauseOnHover: true,
  draggable: true,
  draggablePercent: 0.6,
  showCloseButtonOnHover: false,
  hideProgressBar: false,
  closeButton: 'button',
  icon: true,
  rtl: false
}

// Use plugins
app.use(store)
app.use(router)
app.use(Toast, toastOptions)

// Mount app
app.mount('#app')

// Initialize authentication state after app is mounted
console.log('Main.js - Initializing authentication state')
store.dispatch('auth/initAuth').then(() => {
  console.log('Main.js - Authentication state initialized successfully')
}).catch(error => {
  console.error('Main.js - Failed to initialize authentication state:', error)
  // Clear any invalid auth state
  store.commit('auth/CLEAR_AUTH')
}) 