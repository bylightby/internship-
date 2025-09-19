<template>
  <div class="tasks-page">
    <div class="container mt-4">
      <div class="row">
        <div class="col-12">
          <div class="d-flex justify-content-between align-items-center mb-4">
            <h2>Tasks</h2>
            <button class="btn btn-primary" @click="createTask" v-if="canCreateTask">
              <i class="fas fa-plus"></i> New Task
            </button>
          </div>
          
          <div class="card">
            <div class="card-body">
              <!-- Loading State -->
              <div v-if="loading" class="text-center py-4">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-2">Loading tasks...</p>
              </div>
              
              <!-- Filters -->
              <div v-else class="row mb-3">
                <div class="col-md-4">
                  <input
                    type="text"
                    class="form-control"
                    placeholder="Search tasks..."
                    v-model="searchQuery"
                    @input="debounceSearch"
                  />
                </div>
                <div class="col-md-3">
                  <select class="form-control" v-model="statusFilter" @change="loadTasks">
                    <option value="">All Status</option>
                    <option value="pending">Pending</option>
                    <option value="in_progress">In Progress</option>
                    <option value="completed">Completed</option>
                    <option value="cancelled">Cancelled</option>
                    <option value="on_hold">On Hold</option>
                  </select>
                </div>
                <div class="col-md-3">
                  <select class="form-control" v-model="priorityFilter" @change="loadTasks">
                    <option value="">All Priority</option>
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                    <option value="urgent">Urgent</option>
                  </select>
                </div>
                <div class="col-md-2">
                  <button class="btn btn-outline-secondary w-100" @click="clearFilters">
                    Clear
                  </button>
                </div>
              </div>
              
              <!-- Tasks Table -->
              <div v-if="!loading" class="table-responsive">
                <table class="table table-striped">
                  <thead>
                    <tr>
                      <th>Title</th>
                      <th>Assigned To</th>
                      <th>Status</th>
                      <th>Priority</th>
                      <th>Due Date</th>
                      <th>Progress</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="task in filteredTasks" :key="task.id">
                      <td>
                        <strong>{{ task.title }}</strong>
                        <br>
                        <small class="text-muted">{{ task.description.substring(0, 50) }}...</small>
                      </td>
                      <td>
                        <span v-if="task.assigned_to">
                          {{ task.assigned_to.first_name }} {{ task.assigned_to.last_name }}
                        </span>
                      </td>
                      <td>
                        <span :class="getStatusClass(task.status)">
                          {{ getStatusLabel(task.status) }}
                        </span>
                      </td>
                      <td>
                        <span :class="getPriorityClass(task.priority)">
                          {{ getPriorityLabel(task.priority) }}
                        </span>
                      </td>
                      <td>
                        <span :class="{ 'text-danger': task.is_overdue }">
                          {{ formatDate(task.due_date) }}
                        </span>
                      </td>
                      <td>
                        <div class="progress" style="height: 20px;">
                          <div 
                            class="progress-bar" 
                            :class="getProgressClass(task.progress_percentage)"
                            :style="{ width: task.progress_percentage + '%' }"
                          >
                            {{ task.progress_percentage }}%
                          </div>
                        </div>
                      </td>
                      <td>
                        <div class="btn-group" role="group">
                          <button class="btn btn-sm btn-info me-1" @click="viewTask(task)">
                            <i class="fas fa-eye"></i>
                          </button>
                          <button 
                            class="btn btn-sm btn-warning me-1" 
                            @click="editTask(task)"
                            v-if="canEditTask(task)"
                          >
                            <i class="fas fa-edit"></i>
                          </button>
                          <button 
                            class="btn btn-sm btn-danger" 
                            @click="deleteTask(task)"
                            v-if="canDeleteTask(task)"
                          >
                            <i class="fas fa-trash"></i>
                          </button>
                        </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
                
                <!-- Empty State -->
                <div v-if="filteredTasks.length === 0 && !loading" class="text-center py-4">
                  <i class="fas fa-tasks fa-3x text-muted mb-3"></i>
                  <h5 class="text-muted">No tasks found</h5>
                  <p class="text-muted">Try adjusting your filters or create a new task.</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapState, mapActions } from 'vuex'
import moment from 'moment'

export default {
  name: 'Tasks',
  data() {
    return {
      searchQuery: '',
      statusFilter: '',
      priorityFilter: '',
      searchTimeout: null
    }
  },
  computed: {
    ...mapState('tasks', ['tasks', 'loading']),
    ...mapState('auth', ['user']),
    
    filteredTasks() {
      return this.tasks.filter(task => {
        const matchesSearch = task.title.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
                            task.description.toLowerCase().includes(this.searchQuery.toLowerCase())
        const matchesStatus = !this.statusFilter || task.status === this.statusFilter
        const matchesPriority = !this.priorityFilter || task.priority === this.priorityFilter
        return matchesSearch && matchesStatus && matchesPriority
      })
    },
    
    canCreateTask() {
      return this.user && (this.user.role === 'admin' || this.user.role === 'supervisor')
    }
  },
  methods: {
    ...mapActions('tasks', ['fetchTasks', 'deleteTaskAction']),
    
    async loadTasks() {
      try {
        const params = {}
        if (this.statusFilter) params.status = this.statusFilter
        if (this.priorityFilter) params.priority = this.priorityFilter
        await this.fetchTasks(params)
      } catch (error) {
        console.error('Error loading tasks:', error)
        // Handle different error response formats
        let errorMessage = 'Failed to load tasks'
        if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message
        } else if (error.message) {
          errorMessage = error.message
        }
        
        // Use toast if available, otherwise console.log
        if (this.$toast) {
          this.$toast.error(errorMessage)
        } else {
          console.error(errorMessage)
        }
      }
    },
    
    debounceSearch() {
      clearTimeout(this.searchTimeout)
      this.searchTimeout = setTimeout(() => {
        // Search is handled by computed property
      }, 300)
    },
    
    clearFilters() {
      this.searchQuery = ''
      this.statusFilter = ''
      this.priorityFilter = ''
      this.loadTasks()
    },
    
    createTask() {
      this.$router.push('/tasks/new')
    },
    
    viewTask(task) {
      this.$router.push(`/tasks/${task.id}`)
    },
    
    editTask(task) {
      this.$router.push(`/tasks/${task.id}/edit`)
    },
    
    async deleteTask(task) {
      if (confirm(`Are you sure you want to delete "${task.title}"?`)) {
        try {
          await this.deleteTaskAction(task.id)
          this.$toast.success('Task deleted successfully')
        } catch (error) {
          console.error('Error deleting task:', error)
          this.$toast.error('Failed to delete task')
        }
      }
    },
    
    canEditTask(task) {
      return this.user && (
        this.user.role === 'admin' || 
        this.user.role === 'supervisor' || 
        task.assigned_by === this.user.id ||
        task.assigned_to === this.user.id
      )
    },
    
    canDeleteTask(task) {
      return this.user && (
        this.user.role === 'admin' || 
        this.user.role === 'supervisor' || 
        task.assigned_by === this.user.id
      )
    },
    
    getStatusClass(status) {
      const classes = {
        pending: 'badge bg-warning',
        in_progress: 'badge bg-info',
        completed: 'badge bg-success',
        cancelled: 'badge bg-secondary',
        on_hold: 'badge bg-dark'
      }
      return classes[status] || 'badge bg-secondary'
    },
    
    getStatusLabel(status) {
      const labels = {
        pending: 'Pending',
        in_progress: 'In Progress',
        completed: 'Completed',
        cancelled: 'Cancelled',
        on_hold: 'On Hold'
      }
      return labels[status] || status
    },
    
    getPriorityClass(priority) {
      const classes = {
        low: 'badge bg-success',
        medium: 'badge bg-warning',
        high: 'badge bg-danger',
        urgent: 'badge bg-danger'
      }
      return classes[priority] || 'badge bg-secondary'
    },
    
    getPriorityLabel(priority) {
      const labels = {
        low: 'Low',
        medium: 'Medium',
        high: 'High',
        urgent: 'Urgent'
      }
      return labels[priority] || priority
    },
    
    getProgressClass(progress) {
      if (progress >= 80) return 'bg-success'
      if (progress >= 50) return 'bg-warning'
      return 'bg-info'
    },
    
    formatDate(date) {
      return moment(date).format('MMM DD, YYYY')
    }
  },
  async mounted() {
    console.log('Tasks component mounted')
    console.log('Current user:', this.user)
    console.log('Can create task:', this.canCreateTask)
    await this.loadTasks()
  }
}
</script>

<style scoped>
.tasks-page {
  min-height: 100vh;
}

.progress {
  background-color: #e9ecef;
}

.btn-group .btn {
  padding: 0.25rem 0.5rem;
}
</style> 