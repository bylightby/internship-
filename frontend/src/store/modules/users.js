import api from '@/services/api'

const state = {
  users: [],
  currentUser: null,
  loading: false,
  filters: {
    role: '',
    department: '',
    search: ''
  },
  pagination: {
    page: 1,
    count: 0,
    next: null,
    previous: null
  }
}

const mutations = {
  SET_USERS(state, users) {
    state.users = users
  },
  SET_CURRENT_USER(state, user) {
    state.currentUser = user
  },
  ADD_USER(state, user) {
    state.users.unshift(user)
  },
  UPDATE_USER(state, updatedUser) {
    const index = state.users.findIndex(user => user.id === updatedUser.id)
    if (index !== -1) {
      state.users.splice(index, 1, updatedUser)
    }
  },
  REMOVE_USER(state, userId) {
    state.users = state.users.filter(user => user.id !== userId)
  },
  SET_LOADING(state, loading) {
    state.loading = loading
  },
  SET_FILTERS(state, filters) {
    state.filters = { ...state.filters, ...filters }
  },
  SET_PAGINATION(state, pagination) {
    state.pagination = pagination
  }
}

const actions = {
  async fetchUsers({ commit, state }, params = {}) {
    commit('SET_LOADING', true)
    try {
      const response = await api.get('/users/', { params })
      commit('SET_USERS', response.data.results || response.data)
      if (response.data.pagination) {
        commit('SET_PAGINATION', response.data.pagination)
      }
    } catch (error) {
      console.error('Error fetching users:', error)
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchUser({ commit }, userId) {
    try {
      const response = await api.get(`/users/${userId}/`)
      const user = response.data
      commit('SET_CURRENT_USER', user)
      return user
    } catch (error) {
      console.error('Error fetching user:', error)
      throw error
    }
  },

  async createUser({ commit }, userData) {
    try {
      const response = await api.post('/users/', userData)
      const user = response.data
      commit('ADD_USER', user)
      return user
    } catch (error) {
      console.error('Error creating user:', error)
      throw error
    }
  },

  async updateUser({ commit }, { id, data }) {
    try {
      const response = await api.patch(`/users/${id}/`, data)
      const updatedUser = response.data
      commit('UPDATE_USER', updatedUser)
      commit('SET_CURRENT_USER', updatedUser)
      return updatedUser
    } catch (error) {
      console.error('Error updating user:', error)
      throw error
    }
  },

  async deleteUser({ commit }, userId) {
    try {
      await api.delete(`/users/${userId}/`)
      commit('REMOVE_USER', userId)
    } catch (error) {
      console.error('Error deleting user:', error)
      throw error
    }
  },

  setFilters({ commit }, filters) {
    commit('SET_FILTERS', filters)
  },

  clearFilters({ commit }) {
    commit('SET_FILTERS', {
      role: '',
      department: '',
      search: ''
    })
  }
}

const getters = {
  allUsers: state => state.users,
  currentUser: state => state.currentUser,
  isLoading: state => state.loading,
  filters: state => state.filters,
  pagination: state => state.pagination,
  
  usersByRole: state => {
    const grouped = {}
    state.users.forEach(user => {
      if (!grouped[user.role]) {
        grouped[user.role] = []
      }
      grouped[user.role].push(user)
    })
    return grouped
  },
  
  admins: state => state.users.filter(user => user.role === 'admin'),
  supervisors: state => state.users.filter(user => user.role === 'supervisor'),
  interns: state => state.users.filter(user => user.role === 'intern'),
  
  availableForTaskAssignment: state => {
    return state.users.filter(user => user.role === 'intern' || user.role === 'supervisor')
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
} 