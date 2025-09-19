import api from '@/services/api'

const state = {
  dashboardData: null,
  userStats: {},
  loading: false
}

const mutations = {
  SET_DASHBOARD_DATA(state, data) {
    state.dashboardData = data
  },
  SET_USER_STATS(state, { userId, stats }) {
    state.userStats = { ...state.userStats, [userId]: stats }
  },
  SET_LOADING(state, loading) {
    state.loading = loading
  }
}

const actions = {
  async fetchDashboardData({ commit }) {
    commit('SET_LOADING', true)
    try {
      console.log('=== ANALYTICS DEBUG ===')
      console.log('Fetching dashboard data...')
      const response = await api.get('/analytics/dashboard/')
      console.log('Dashboard response:', response.data)
      commit('SET_DASHBOARD_DATA', response.data)
      console.log('Dashboard data committed to store')
      return response.data
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchUserStats({ commit }, userId) {
    commit('SET_LOADING', true)
    try {
      const response = await api.get(`/analytics/user_stats/?user_id=${userId}`)
      commit('SET_USER_STATS', { userId, stats: response.data })
      return response.data
    } catch (error) {
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  }
}

const getters = {
  dashboardData: state => state.dashboardData,
  userStats: state => userId => state.userStats[userId] || null,
  isLoading: state => state.loading,
  
  // Computed analytics
  totalTasks: state => state.dashboardData?.total_tasks || 0,
  completedTasks: state => state.dashboardData?.completed_tasks || 0,
  pendingTasks: state => state.dashboardData?.pending_tasks || 0,
  overdueTasks: state => state.dashboardData?.overdue_tasks || 0,
  completionRate: state => state.dashboardData?.completion_rate || 0,
  
  tasksByStatus: state => state.dashboardData?.tasks_by_status || {},
  tasksByPriority: state => state.dashboardData?.tasks_by_priority || {},
  recentTasks: state => state.dashboardData?.recent_tasks || [],
  upcomingDeadlines: state => state.dashboardData?.upcoming_deadlines || []
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
} 