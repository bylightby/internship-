import api from '@/services/api'

const state = {
  tasks: [],
  currentTask: null,
  loading: false,
  filters: {
    status: '',
    priority: '',
    assigned_to: '',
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
  SET_TASKS(state, tasks) {
    state.tasks = tasks
  },
  SET_CURRENT_TASK(state, task) {
    state.currentTask = task
  },
  ADD_TASK(state, task) {
    state.tasks.unshift(task)
  },
  UPDATE_TASK(state, updatedTask) {
    const index = state.tasks.findIndex(task => task.id === updatedTask.id)
    if (index !== -1) {
      state.tasks.splice(index, 1, updatedTask)
    }
  },
  REMOVE_TASK(state, taskId) {
    state.tasks = state.tasks.filter(task => task.id !== taskId)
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
  async fetchTasks({ commit, state }, params = {}) {
    commit('SET_LOADING', true)
    try {
      const response = await api.get('/tasks/', { params })
      console.log('Tasks API response:', response.data)
      commit('SET_TASKS', response.data.results || response.data)
      if (response.data.pagination) {
        commit('SET_PAGINATION', response.data.pagination)
      }
    } catch (error) {
      console.error('Error fetching tasks:', error)
      // Set empty tasks array on error to prevent undefined issues
      commit('SET_TASKS', [])
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchTask({ commit }, taskId) {
    try {
      const response = await api.get(`/tasks/${taskId}/`)
      const task = response.data
      commit('SET_CURRENT_TASK', task)
      return task
    } catch (error) {
      console.error('Error fetching task:', error)
      throw error
    }
  },

  async createTask({ commit }, taskData) {
    try {
      console.log('Creating task with data:', taskData)
      const response = await api.post('/tasks/', taskData)
      console.log('Task creation response:', response)
      const task = response.data
      commit('ADD_TASK', task)
      return task
    } catch (error) {
      console.error('Error creating task:', error)
      throw error
    }
  },

  async updateTask({ commit }, { id, data }) {
    try {
      const response = await api.patch(`/tasks/${id}/`, data)
      const updatedTask = response.data
      commit('UPDATE_TASK', updatedTask)
      commit('SET_CURRENT_TASK', updatedTask)
      return updatedTask
    } catch (error) {
      console.error('Error updating task:', error)
      throw error
    }
  },

  async deleteTaskAction({ commit }, taskId) {
    try {
      await api.delete(`/tasks/${taskId}/`)
      commit('REMOVE_TASK', taskId)
    } catch (error) {
      console.error('Error deleting task:', error)
      throw error
    }
  },

  async updateProgressAction({ commit }, { taskId, progress }) {
    try {
      const response = await api.post(`/tasks/${taskId}/update_progress/`, {
        progress_percentage: progress
      })
      const updatedTask = response.data
      commit('UPDATE_TASK', updatedTask)
      commit('SET_CURRENT_TASK', updatedTask)
      return updatedTask
    } catch (error) {
      console.error('Error updating progress:', error)
      throw error
    }
  },

  async addCommentAction({ commit }, { taskId, content }) {
    try {
      const response = await api.post(`/tasks/${taskId}/add_comment/`, {
        content: content
      })
      return response.data
    } catch (error) {
      console.error('Error adding comment:', error)
      throw error
    }
  },

  async deleteCommentAction({ commit }, { taskId, commentId }) {
    try {
      await api.delete(`/comments/${commentId}/`)
    } catch (error) {
      console.error('Error deleting comment:', error)
      throw error
    }
  },

  setFilters({ commit }, filters) {
    commit('SET_FILTERS', filters)
  },

  clearFilters({ commit }) {
    commit('SET_FILTERS', {
      status: '',
      priority: '',
      assigned_to: '',
      search: ''
    })
  }
}

const getters = {
  allTasks: state => state.tasks,
  currentTask: state => state.currentTask,
  isLoading: state => state.loading,
  filters: state => state.filters,
  pagination: state => state.pagination,
  
  tasksByStatus: state => {
    const grouped = {}
    state.tasks.forEach(task => {
      if (!grouped[task.status]) {
        grouped[task.status] = []
      }
      grouped[task.status].push(task)
    })
    return grouped
  },
  
  tasksByPriority: state => {
    const grouped = {}
    state.tasks.forEach(task => {
      if (!grouped[task.priority]) {
        grouped[task.priority] = []
      }
      grouped[task.priority].push(task)
    })
    return grouped
  },
  
  overdueTasks: state => state.tasks.filter(task => task.is_overdue),
  completedTasks: state => state.tasks.filter(task => task.status === 'completed'),
  pendingTasks: state => state.tasks.filter(task => task.status === 'pending'),
  inProgressTasks: state => state.tasks.filter(task => task.status === 'in_progress')
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
} 