<template>
  <div class="task-form">
    <!-- Header with Logout Button -->
    <div class="bg-primary text-white py-3 mb-4">
      <div class="container">
        <div class="row align-items-center">
          <div class="col-md-8">
            <h4 class="mb-0">
              <i class="fas fa-edit me-2"></i>
              {{ isEditing ? 'Edit Task' : 'Create New Task' }}
            </h4>
          </div>
          <div class="col-md-4 text-end">
            <button 
              class="btn btn-outline-light btn-sm" 
              @click="logout"
              title="Logout"
            >
              <i class="fas fa-sign-out-alt me-1"></i>
              Logout
            </button>
          </div>
        </div>
      </div>
    </div>

    <div class="container mt-4">
      <div class="row justify-content-center">
        <div class="col-md-8">
          <div class="card">
            <div class="card-header">
              <h3>{{ isEditing ? 'Edit Task' : 'Create New Task' }}</h3>
            </div>
            <div class="card-body">
              <!-- Loading State -->
              <div v-if="loading" class="text-center py-4">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-2">Loading form...</p>
              </div>
              
              <!-- Form -->
              <form v-else @submit.prevent="saveTask">
                <div class="mb-3">
                  <label for="title" class="form-label">Title *</label>
                  <input
                    type="text"
                    class="form-control"
                    :class="{ 'is-invalid': errors.title }"
                    id="title"
                    v-model="form.title"
                    required
                  />
                  <div class="invalid-feedback" v-if="errors.title">
                    {{ errors.title }}
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="description" class="form-label">Description *</label>
                  <textarea
                    class="form-control"
                    :class="{ 'is-invalid': errors.description }"
                    id="description"
                    v-model="form.description"
                    rows="4"
                    required
                  ></textarea>
                  <div class="invalid-feedback" v-if="errors.description">
                    {{ errors.description }}
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6">
                    <div class="mb-3">
                      <label for="assigned_to" class="form-label">Assigned To *</label>
                      <select 
                        class="form-control" 
                        :class="{ 'is-invalid': errors.assigned_to_id }"
                        id="assigned_to" 
                        v-model="form.assigned_to_id" 
                        required
                      >
                        <option value="">Select User</option>
                        <option 
                          v-for="user in availableUsers" 
                          :key="user.id" 
                          :value="user.id"
                        >
                          {{ user.first_name }} {{ user.last_name }} ({{ user.role }})
                        </option>
                      </select>
                      <div class="invalid-feedback" v-if="errors.assigned_to_id">
                        {{ errors.assigned_to_id }}
                      </div>
                    </div>
                  </div>
                  <div class="col-md-6">
                    <div class="mb-3">
                      <label for="due_date" class="form-label">Due Date *</label>
                      <input
                        type="datetime-local"
                        class="form-control"
                        :class="{ 'is-invalid': errors.due_date }"
                        id="due_date"
                        v-model="form.due_date"
                        required
                      />
                      <div class="invalid-feedback" v-if="errors.due_date">
                        {{ errors.due_date }}
                      </div>
                    </div>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6">
                    <div class="mb-3">
                      <label for="priority" class="form-label">Priority *</label>
                      <select 
                        class="form-control" 
                        :class="{ 'is-invalid': errors.priority }"
                        id="priority" 
                        v-model="form.priority" 
                        required
                      >
                        <option value="">Select Priority</option>
                        <option value="low">Low</option>
                        <option value="medium">Medium</option>
                        <option value="high">High</option>
                        <option value="urgent">Urgent</option>
                      </select>
                      <div class="invalid-feedback" v-if="errors.priority">
                        {{ errors.priority }}
                      </div>
                    </div>
                  </div>
                  <div class="col-md-6">
                    <div class="mb-3">
                      <label for="status" class="form-label">Status *</label>
                      <select 
                        class="form-control" 
                        :class="{ 'is-invalid': errors.status }"
                        id="status" 
                        v-model="form.status" 
                        required
                      >
                        <option value="">Select Status</option>
                        <option value="pending">Pending</option>
                        <option value="in_progress">In Progress</option>
                        <option value="completed">Completed</option>
                        <option value="cancelled">Cancelled</option>
                        <option value="on_hold">On Hold</option>
                      </select>
                      <div class="invalid-feedback" v-if="errors.status">
                        {{ errors.status }}
                      </div>
                    </div>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6">
                    <div class="mb-3">
                      <label for="estimated_hours" class="form-label">Estimated Hours</label>
                      <input
                        type="number"
                        step="0.5"
                        class="form-control"
                        :class="{ 'is-invalid': errors.estimated_hours }"
                        id="estimated_hours"
                        v-model="form.estimated_hours"
                        min="0"
                      />
                      <div class="invalid-feedback" v-if="errors.estimated_hours">
                        {{ errors.estimated_hours }}
                      </div>
                    </div>
                  </div>
                  <div class="col-md-6">
                    <div class="mb-3">
                      <label for="progress_percentage" class="form-label">Progress (%)</label>
                      <input
                        type="number"
                        class="form-control"
                        :class="{ 'is-invalid': errors.progress_percentage }"
                        id="progress_percentage"
                        v-model="form.progress_percentage"
                        min="0"
                        max="100"
                      />
                      <div class="invalid-feedback" v-if="errors.progress_percentage">
                        {{ errors.progress_percentage }}
                      </div>
                    </div>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="notes" class="form-label">Notes</label>
                  <textarea
                    class="form-control"
                    :class="{ 'is-invalid': errors.notes }"
                    id="notes"
                    v-model="form.notes"
                    rows="3"
                  ></textarea>
                  <div class="invalid-feedback" v-if="errors.notes">
                    {{ errors.notes }}
                  </div>
                </div>
                
                <div class="d-flex justify-content-between">
                  <button type="button" class="btn btn-secondary" @click="cancel">
                    Cancel
                  </button>
                  <button 
                    type="submit" 
                    class="btn btn-primary"
                    :disabled="saving"
                  >
                    <span v-if="saving" class="spinner-border spinner-border-sm me-2" role="status"></span>
                    {{ isEditing ? 'Update Task' : 'Create Task' }}
                  </button>
                </div>
              </form>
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
  name: 'TaskForm',
  data() {
    return {
      form: {
        title: '',
        description: '',
        assigned_to_id: '',
        due_date: '',
        priority: '',
        status: '',
        estimated_hours: '',
        progress_percentage: 0,
        notes: ''
      },
      errors: {},
      saving: false,
      loading: true
    }
  },
  computed: {
    ...mapState('auth', ['user']),
    ...mapState('users', ['users']),
    
    isEditing() {
      return this.$route.params.id !== undefined
    },
    
    availableUsers() {
      // Filter users based on current user's role
      console.log('DEBUG: Current user:', this.user)
      console.log('DEBUG: All users:', this.users)
      
      if (!this.user) {
        console.log('DEBUG: No current user')
        return []
      }
      
      let filteredUsers = []
      if (this.user.role === 'admin') {
        filteredUsers = this.users.filter(u => u.role === 'intern' || u.role === 'supervisor')
        console.log('DEBUG: Admin filtering - available users:', filteredUsers)
      } else if (this.user.role === 'supervisor') {
        filteredUsers = this.users.filter(u => u.role === 'intern')
        console.log('DEBUG: Supervisor filtering - available users:', filteredUsers)
      } else {
        console.log('DEBUG: User role not admin or supervisor:', this.user.role)
      }
      
      return filteredUsers
    }
  },
  methods: {
    ...mapActions('tasks', ['createTask', 'updateTask', 'fetchTask']),
    ...mapActions('users', ['fetchUsers']),
    
    async loadUsers() {
      try {
        console.log('Loading users...')
        await this.fetchUsers()
        console.log('Users loaded:', this.users)
      } catch (error) {
        console.error('Error loading users:', error)
        this.$toast.error('Failed to load users')
      }
    },
    
    async loadTask() {
      if (!this.isEditing) return
      
      try {
        const taskId = this.$route.params.id
        const task = await this.fetchTask(taskId)
        
        this.form = {
          title: task.title,
          description: task.description,
          assigned_to_id: task.assigned_to.id,
          due_date: moment(task.due_date).format('YYYY-MM-DDTHH:mm'),
          priority: task.priority,
          status: task.status,
          estimated_hours: task.estimated_hours || '',
          progress_percentage: task.progress_percentage,
          notes: task.notes || ''
        }
      } catch (error) {
        console.error('Error loading task:', error)
        this.$toast.error('Failed to load task')
        this.$router.push('/tasks')
      }
    },
    
    async saveTask() {
      this.saving = true
      this.errors = {}
      
      try {
        const taskData = {
          ...this.form,
          assigned_to_id: parseInt(this.form.assigned_to_id),
          estimated_hours: this.form.estimated_hours ? parseFloat(this.form.estimated_hours) : null,
          progress_percentage: parseInt(this.form.progress_percentage)
        }
        
        if (this.isEditing) {
          await this.updateTask({ id: this.$route.params.id, data: taskData })
          console.log('Task updated successfully')
        } else {
          console.log('About to create task with data:', taskData)
          const result = await this.createTask(taskData)
          console.log('Task creation result:', result)
          console.log('Task created successfully')
        }
        
        // Navigate after successful operation
        this.$router.push('/tasks')
      } catch (error) {
        console.error('Error saving task:', error)
        
        // More defensive error handling
        try {
          if (error && error.response && error.response.data) {
            if (error.response.data.error) {
              this.$toast.error(error.response.data.error)
            } else {
              // Handle validation errors
              this.errors = error.response.data
            }
          } else if (error && error.message) {
            this.$toast.error(error.message)
          } else {
            this.$toast.error('Failed to save task')
          }
        } catch (toastError) {
          console.error('Error showing toast:', toastError)
          // Fallback error handling
          alert('An error occurred while saving the task')
        }
      } finally {
        this.saving = false
      }
    },
    
    cancel() {
      this.$router.push('/tasks')
    },

         async logout() {
       try {
         await this.$store.dispatch('auth/logout')
         this.$toast.success('Successfully logged out')
         this.$router.push('/login')
       } catch (error) {
         console.error('Logout error:', error)
         this.$toast.error('Error logging out')
         // Even if logout fails, try to redirect
         this.$router.push('/login')
       }
     }
  },
  async mounted() {
    await this.loadUsers()
    await this.loadTask()
    this.loading = false
  }
}
</script>

<style scoped>
.task-form {
  min-height: 100vh;
}

.form-control.is-invalid {
  border-color: #dc3545;
}

.invalid-feedback {
  display: block;
}
</style> 