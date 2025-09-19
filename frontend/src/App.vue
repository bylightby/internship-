<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container">
        <router-link class="navbar-brand" to="/">
          <i class="fas fa-tasks me-2"></i>
          Intern Tracker
        </router-link>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav me-auto" v-if="isAuthenticated">
            <li class="nav-item">
              <router-link class="nav-link" to="/dashboard">
                <i class="fas fa-chart-line me-1"></i>
                Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/tasks">
                <i class="fas fa-list-check me-1"></i>
                Tasks
              </router-link>
            </li>
            <li class="nav-item" v-if="isAdmin || isSupervisor">
              <router-link class="nav-link" to="/users">
                <i class="fas fa-users me-1"></i>
                Users
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/analytics">
                <i class="fas fa-chart-bar me-1"></i>
                Analytics
              </router-link>
            </li>
          </ul>
          
          <ul class="navbar-nav" v-if="isAuthenticated" :key="'auth-nav-' + (isAuthenticated ? 'true' : 'false')">
            <li class="nav-item dropdown">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                <i class="fas fa-bell me-1"></i>
                <span class="badge bg-danger" v-if="unreadNotifications > 0">{{ unreadNotifications }}</span>
              </a>
              <ul class="dropdown-menu dropdown-menu-end">
                <li v-for="notification in recentNotifications" :key="notification.id">
                  <a class="dropdown-item" href="#" @click="markNotificationAsRead(notification.id)">
                    {{ notification.message }}
                  </a>
                </li>
                <li v-if="recentNotifications.length === 0">
                  <span class="dropdown-item-text">No new notifications</span>
                </li>
              </ul>
            </li>
            
            <li class="nav-item dropdown">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                <i class="fas fa-user-circle me-1"></i>
                {{ currentUser?.first_name || currentUser?.username || 'User' }}
              </a>
              <ul class="dropdown-menu dropdown-menu-end">
                <li>
                  <router-link class="dropdown-item" to="/profile">
                    <i class="fas fa-user me-2"></i>
                    Profile
                  </router-link>
                </li>
                <li><hr class="dropdown-divider"></li>
                <li>
                  <a class="dropdown-item" href="#" @click="logout">
                    <i class="fas fa-sign-out-alt me-2"></i>
                    Logout
                  </a>
                </li>
              </ul>
            </li>
          </ul>
          
          <ul class="navbar-nav" v-else :key="'guest-nav-' + (isAuthenticated ? 'true' : 'false')">
            <li class="nav-item">
              <router-link class="nav-link" to="/login">
                <i class="fas fa-sign-in-alt me-1"></i>
                Login
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/register">
                <i class="fas fa-user-plus me-1"></i>
                Register
              </router-link>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <main class="container-fluid py-4">
      <router-view />
    </main>

    <footer class="bg-light py-4 mt-5">
      <div class="container text-center">
        <p class="text-muted mb-0">
          © 2024 Intern Tracking System. Developed for educational institutions.
        </p>
      </div>
    </footer>
  </div>
</template>

<script>
import { computed, onMounted, watch, ref, nextTick } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'

export default {
  name: 'App',
  setup() {
    const store = useStore()
    const router = useRouter()
    const toast = useToast()
    const authInitialized = ref(false)

    // Improved authentication state management
    const isAuthenticated = computed(() => {
      const token = store.state.auth.token
      const user = store.state.auth.user
      const isAuth = Boolean(token && user)
      console.log('App.vue - isAuthenticated computed - token:', !!token, 'user:', !!user, 'result:', isAuth)
      return isAuth
    })

    const currentUser = computed(() => {
      const user = store.state.auth.user
      console.log('App.vue - currentUser computed:', user)
      return user
    })

    const isAdmin = computed(() => {
      const user = currentUser.value
      const isAdminUser = user?.role === 'admin'
      console.log('App.vue - isAdmin computed:', isAdminUser)
      return isAdminUser
    })

    const isSupervisor = computed(() => {
      const user = currentUser.value
      const isSupervisorUser = user?.role === 'supervisor'
      console.log('App.vue - isSupervisor computed:', isSupervisorUser)
      return isSupervisorUser
    })

    const unreadNotifications = computed(() => store.state.notifications?.unreadCount || 0)
    const recentNotifications = computed(() => store.state.notifications?.recent || [])

    const logout = async () => {
      try {
        console.log('App.vue - Logout initiated')
        await store.dispatch('auth/logout')
        console.log('App.vue - Logout successful')
        toast.success('Successfully logged out')
        
        // Force a re-render by waiting for the next tick
        await nextTick()
        
        // Navigate to login page
        router.push('/login')
      } catch (error) {
        console.error('App.vue - Logout error:', error)
        toast.error('Error logging out')
        
        // Even if logout fails, try to clear local state and redirect
        try {
          store.commit('auth/CLEAR_AUTH')
          router.push('/login')
        } catch (fallbackError) {
          console.error('App.vue - Fallback logout error:', fallbackError)
          // Force page reload as last resort
          window.location.href = '/login'
        }
      }
    }

    const markNotificationAsRead = async (notificationId) => {
      try {
        await store.dispatch('notifications/markAsRead', notificationId)
      } catch (error) {
        toast.error('Error marking notification as read')
      }
    }

    // Watch for authentication state changes and force re-renders
    watch(() => store.state.auth.token, (newToken, oldToken) => {
      console.log('App.vue - Token changed:', !!oldToken, '->', !!newToken)
      // Force re-render when token changes
    }, { immediate: true })

    watch(() => store.state.auth.user, (newUser, oldUser) => {
      console.log('App.vue - User changed:', !!oldUser, '->', !!newUser)
      // Force re-render when user changes
    }, { immediate: true })

    // Initialize authentication state
    onMounted(async () => {
      console.log('App.vue - Component mounted')
      
      // Check if we need to initialize auth
      if (store.state.auth.token && !store.state.auth.user) {
        console.log('App.vue - Initializing auth state')
        try {
          await store.dispatch('auth/getProfile')
          console.log('App.vue - Auth state initialized successfully')
        } catch (error) {
          console.error('App.vue - Failed to initialize auth state:', error)
          // Clear invalid auth state
          store.commit('auth/CLEAR_AUTH')
        }
      }
      
      // Fetch notifications if authenticated
      if (isAuthenticated.value) {
        try {
          await store.dispatch('notifications/fetchNotifications')
        } catch (error) {
          console.error('App.vue - Failed to fetch notifications:', error)
        }
      }
      
      authInitialized.value = true
    })

    return {
      isAuthenticated,
      currentUser,
      isAdmin,
      isSupervisor,
      unreadNotifications,
      recentNotifications,
      logout,
      markNotificationAsRead
    }
  }
}
</script>

<style>
#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

main {
  flex: 1;
}

.navbar-brand {
  font-weight: bold;
}

.dropdown-menu {
  max-height: 300px;
  overflow-y: auto;
}

.badge {
  font-size: 0.7em;
}

/* Custom scrollbar */
::-webkit-scrollbar {
  width: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #555;
}
</style> 