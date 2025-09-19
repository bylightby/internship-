import api from '@/services/api'

const state = {
  user: null,
  token: localStorage.getItem('access_token') || null,
  refreshToken: localStorage.getItem('refresh_token') || null
}

const mutations = {
  SET_USER(state, user) {
    state.user = user
    console.log('Auth store - SET_USER mutation:', user)
  },
  SET_TOKEN(state, token) {
    state.token = token
    if (token) {
      localStorage.setItem('access_token', token)
      console.log('Auth store - SET_TOKEN mutation: token stored')
    } else {
      localStorage.removeItem('access_token')
      console.log('Auth store - SET_TOKEN mutation: token removed')
    }
  },
  SET_REFRESH_TOKEN(state, refreshToken) {
    state.refreshToken = refreshToken
    if (refreshToken) {
      localStorage.setItem('refresh_token', refreshToken)
      console.log('Auth store - SET_REFRESH_TOKEN mutation: refresh token stored')
    } else {
      localStorage.removeItem('refresh_token')
      console.log('Auth store - SET_REFRESH_TOKEN mutation: refresh token removed')
    }
  },
  CLEAR_AUTH(state) {
    console.log('Auth store - CLEAR_AUTH mutation: clearing all auth data')
    state.user = null
    state.token = null
    state.refreshToken = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    console.log('Auth store - CLEAR_AUTH mutation: auth data cleared')
  }
}

const actions = {
  async login({ commit }, credentials) {
    try {
      console.log('Auth store - Login action initiated')
      const response = await api.post('/auth/login/', credentials)
      const { access, refresh, user } = response.data
      
      console.log('Auth store - Login response:', response.data)
      console.log('Auth store - User data:', user)
      
      commit('SET_TOKEN', access)
      commit('SET_REFRESH_TOKEN', refresh)
      commit('SET_USER', user)
      
      // Set default authorization header
      api.defaults.headers.common['Authorization'] = `Bearer ${access}`
      console.log('Auth store - Login action completed successfully')
      
      return response.data
    } catch (error) {
      console.error('Auth store - Login action failed:', error)
      throw error
    }
  },

  async register({ commit }, userData) {
    try {
      console.log('Auth store - Register action initiated')
      const response = await api.post('/auth/register/', userData)
      const { access, refresh, user } = response.data
      
      commit('SET_TOKEN', access)
      commit('SET_REFRESH_TOKEN', refresh)
      commit('SET_USER', user)
      
      // Set default authorization header
      api.defaults.headers.common['Authorization'] = `Bearer ${access}`
      console.log('Auth store - Register action completed successfully')
      
      return response.data
    } catch (error) {
      console.error('Auth store - Register action failed:', error)
      throw error
    }
  },

  async logout({ commit, state }) {
    console.log('Auth store - Logout action initiated')
    console.log('Auth store - Current state before logout:', {
      hasToken: !!state.token,
      hasRefreshToken: !!state.refreshToken,
      hasUser: !!state.user
    })
    
    try {
      if (state.refreshToken) {
        console.log('Auth store - Sending logout request with refresh token')
        await api.post('/auth/logout/', { refresh: state.refreshToken })
        console.log('Auth store - Backend logout successful')
      } else {
        console.log('Auth store - No refresh token found, proceeding with local cleanup')
      }
    } catch (error) {
      console.error('Auth store - Backend logout error:', error)
      // Even if the backend logout fails, we should still clear local auth
      console.log('Auth store - Proceeding with local cleanup despite backend error')
    } finally {
      console.log('Auth store - Clearing local auth state')
      commit('CLEAR_AUTH')
      delete api.defaults.headers.common['Authorization']
      console.log('Auth store - Logout action completed')
    }
  },

  async refreshToken({ commit, state }) {
    try {
      console.log('Auth store - Refresh token action initiated')
      const response = await api.post('/token/refresh/', {
        refresh: state.refreshToken
      })
      
      const { access } = response.data
      commit('SET_TOKEN', access)
      api.defaults.headers.common['Authorization'] = `Bearer ${access}`
      console.log('Auth store - Refresh token action completed successfully')
      
      return access
    } catch (error) {
      console.error('Auth store - Refresh token action failed:', error)
      commit('CLEAR_AUTH')
      delete api.defaults.headers.common['Authorization']
      throw error
    }
  },

  async getProfile({ commit }) {
    try {
      console.log('Auth store - Get profile action initiated')
      const response = await api.get('/users/profile/')
      commit('SET_USER', response.data)
      console.log('Auth store - Get profile action completed successfully:', response.data)
      return response.data
    } catch (error) {
      console.error('Auth store - Get profile action failed:', error)
      throw error
    }
  },

  async updateProfile({ commit }, profileData) {
    try {
      console.log('Auth store - Update profile action initiated')
      const response = await api.put('/users/update_profile/', profileData)
      commit('SET_USER', response.data)
      console.log('Auth store - Update profile action completed successfully')
      return response.data
    } catch (error) {
      console.error('Auth store - Update profile action failed:', error)
      throw error
    }
  },

  // Initialize auth state from localStorage
  initAuth({ commit, state, dispatch }) {
    console.log('Auth store - initAuth action called')
    console.log('Auth store - Current state - token:', !!state.token)
    console.log('Auth store - Current state - user:', !!state.user)
    
    if (state.token) {
      console.log('Auth store - Token found, setting Authorization header')
      api.defaults.headers.common['Authorization'] = `Bearer ${state.token}`
      
      // If we have a token but no user data, fetch the user profile
      if (!state.user) {
        console.log('Auth store - No user data found, fetching profile...')
        dispatch('getProfile').then(userData => {
          console.log('Auth store - Profile fetched successfully:', userData)
        }).catch(error => {
          console.error('Auth store - Error fetching user profile:', error)
          // If profile fetch fails, clear auth state
          console.log('Auth store - Clearing invalid auth state due to profile fetch failure')
          commit('CLEAR_AUTH')
          delete api.defaults.headers.common['Authorization']
        })
      } else {
        console.log('Auth store - User data already exists:', state.user)
      }
    } else {
      console.log('Auth store - No token found in localStorage')
    }
  }
}

const getters = {
  isAuthenticated: state => {
    const hasToken = !!state.token
    const hasUser = !!state.user
    const isAuth = hasToken && hasUser
    console.log('Auth store - isAuthenticated getter - token:', hasToken)
    console.log('Auth store - isAuthenticated getter - user:', hasUser)
    console.log('Auth store - isAuthenticated getter - result:', isAuth)
    return Boolean(isAuth) // Ensure it returns a boolean
  },
  currentUser: state => state.user,
  token: state => state.token,
  refreshToken: state => state.refreshToken,
  isAdmin: state => state.user?.role === 'admin',
  isSupervisor: state => state.user?.role === 'supervisor',
  isIntern: state => state.user?.role === 'intern'
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
} 