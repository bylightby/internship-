import api from '@/services/api'

const state = {
  notifications: [],
  unreadCount: 0,
  loading: false
}

const mutations = {
  SET_NOTIFICATIONS(state, notifications) {
    state.notifications = notifications
  },
  SET_UNREAD_COUNT(state, count) {
    state.unreadCount = count
  },
  MARK_AS_READ(state, notificationId) {
    const notification = state.notifications.find(n => n.id === notificationId)
    if (notification) {
      notification.is_read = true
      state.unreadCount = Math.max(0, state.unreadCount - 1)
    }
  },
  MARK_ALL_AS_READ(state) {
    state.notifications.forEach(notification => {
      notification.is_read = true
    })
    state.unreadCount = 0
  },
  ADD_NOTIFICATION(state, notification) {
    state.notifications.unshift(notification)
    if (!notification.is_read) {
      state.unreadCount++
    }
  },
  SET_LOADING(state, loading) {
    state.loading = loading
  }
}

const actions = {
  async fetchNotifications({ commit }) {
    commit('SET_LOADING', true)
    try {
      const response = await api.get('/notifications/')
      commit('SET_NOTIFICATIONS', response.data.results || response.data)
      
      // Calculate unread count
      const unreadCount = response.data.results 
        ? response.data.results.filter(n => !n.is_read).length
        : response.data.filter(n => !n.is_read).length
      commit('SET_UNREAD_COUNT', unreadCount)
      
      return response.data
    } catch (error) {
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async markAsRead({ commit }, notificationId) {
    try {
      await api.post(`/notifications/${notificationId}/mark_as_read/`)
      commit('MARK_AS_READ', notificationId)
    } catch (error) {
      throw error
    }
  },

  async markAllAsRead({ commit }) {
    try {
      await api.post('/notifications/mark_all_as_read/')
      commit('MARK_ALL_AS_READ')
    } catch (error) {
      throw error
    }
  }
}

const getters = {
  allNotifications: state => state.notifications,
  unreadNotifications: state => state.notifications.filter(n => !n.is_read),
  readNotifications: state => state.notifications.filter(n => n.is_read),
  recentNotifications: state => state.notifications.slice(0, 5),
  unreadCount: state => state.unreadCount,
  isLoading: state => state.loading
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
} 