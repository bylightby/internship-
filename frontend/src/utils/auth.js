import store from '@/store'
import router from '@/router'
import { useToast } from 'vue-toastification'

/**
 * Global logout function that can be called from any component
 * This ensures logout functionality is always accessible
 */
export const globalLogout = async () => {
  const toast = useToast()
  
  try {
    console.log('Global logout function called')
    
    // Dispatch logout action
    await store.dispatch('auth/logout')
    
    // Show success message
    toast.success('Successfully logged out')
    
    // Navigate to login page
    router.push('/login')
    
    console.log('Global logout completed successfully')
  } catch (error) {
    console.error('Global logout error:', error)
    
    // Show error message
    toast.error('Error logging out')
    
    // Even if logout fails, try to clear local state and redirect
    try {
      store.commit('auth/CLEAR_AUTH')
      router.push('/login')
    } catch (fallbackError) {
      console.error('Global logout fallback error:', fallbackError)
      // Force page reload as last resort
      window.location.href = '/login'
    }
  }
}

/**
 * Check if user is authenticated
 */
export const isAuthenticated = () => {
  return store.getters['auth/isAuthenticated']
}

/**
 * Get current user
 */
export const getCurrentUser = () => {
  return store.state.auth.user
}

/**
 * Check if user is admin
 */
export const isAdmin = () => {
  const user = getCurrentUser()
  return user?.role === 'admin'
}

/**
 * Check if user is supervisor
 */
export const isSupervisor = () => {
  const user = getCurrentUser()
  return user?.role === 'supervisor'
}

/**
 * Check if user is intern
 */
export const isIntern = () => {
  const user = getCurrentUser()
  return user?.role === 'intern'
}
