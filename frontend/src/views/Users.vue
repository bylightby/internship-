<template>
  <div class="users-page">
    <div class="container-fluid mt-4">
      <!-- Header Section -->
      <div class="row mb-4">
        <div class="col-md-6">
          <h2 class="mb-0">
            <i class="fas fa-users me-2"></i>Users Management
          </h2>
          <p class="text-muted">Manage system users and their roles</p>
        </div>
        <div class="col-md-6 text-end">
          <button 
            v-if="canCreateUsers"
            @click="showCreateModal = true" 
            class="btn btn-primary me-2"
          >
            <i class="fas fa-plus me-1"></i>Add User
          </button>

        </div>
      </div>

      <!-- Stats Cards -->
      <div class="row mb-4">
        <div class="col-md-3">
          <div class="card bg-primary text-white">
            <div class="card-body">
              <div class="d-flex justify-content-between">
                <div>
                  <h4 class="mb-0">{{ stats.total }}</h4>
                  <small>Total Users</small>
                </div>
                <i class="fas fa-users fa-2x opacity-75"></i>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-success text-white">
            <div class="card-body">
              <div class="d-flex justify-content-between">
                <div>
                  <h4 class="mb-0">{{ stats.active }}</h4>
                  <small>Active Users</small>
                  <div class="mt-2">
                    <small class="opacity-75">{{ Math.round((stats.active / stats.total) * 100) || 0 }}%</small>
                  </div>
                </div>
                <i class="fas fa-user-check fa-2x opacity-75"></i>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-info text-white">
            <div class="card-body">
              <div class="d-flex justify-content-between">
                <div>
                  <h4 class="mb-0">{{ stats.interns }}</h4>
                  <small>Interns</small>
                  <div v-if="backendStats?.by_role?.intern" class="mt-2">
                    <small class="opacity-75">{{ Math.round((stats.interns / stats.total) * 100) || 0 }}%</small>
                  </div>
                </div>
                <i class="fas fa-graduation-cap fa-2x opacity-75"></i>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-warning text-white">
            <div class="card-body">
              <div class="d-flex justify-content-between">
                <div>
                  <h4 class="mb-0">{{ stats.supervisors }}</h4>
                  <small>Supervisors</small>
                  <div v-if="backendStats?.by_role?.supervisor" class="mt-2">
                    <small class="opacity-75">{{ Math.round((stats.supervisors / stats.total) * 100) || 0 }}%</small>
                  </div>
                </div>
                <i class="fas fa-user-tie fa-2x opacity-75"></i>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Filters and Search -->
      <div class="card mb-4">
        <div class="card-body">
          <div class="row">
            <div class="col-md-4">
              <div class="input-group">
                <span class="input-group-text">
                  <i class="fas fa-search"></i>
                </span>
                <input
                  v-model="filters.search"
                  type="text"
                  class="form-control"
                  placeholder="Search users..."
                  @input="debounceSearch"
                >
              </div>
            </div>
            <div class="col-md-3">
              <select v-model="filters.role" class="form-select" @change="applyFilters">
                <option value="">All Roles</option>
                <option value="admin">Admin</option>
                <option value="supervisor">Supervisor</option>
                <option value="intern">Intern</option>
              </select>
            </div>
            <div class="col-md-3">
              <select v-model="filters.status" class="form-select" @change="applyFilters">
                <option value="">All Status</option>
                <option value="true">Active</option>
                <option value="false">Inactive</option>
              </select>
            </div>
            <div class="col-md-2">
              <button @click="clearFilters" class="btn btn-outline-secondary w-100">
                <i class="fas fa-times me-1"></i>Clear
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Users Table -->
      <div class="card">
        <div class="card-body">
          <div class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>
                    <input 
                      type="checkbox" 
                      v-model="selectAll"
                      @change="toggleSelectAll"
                      class="form-check-input"
                    >
                  </th>
                  <th @click="sortBy('username')" class="cursor-pointer">
                    Username
                    <i class="fas fa-sort ms-1"></i>
                  </th>
                  <th @click="sortBy('first_name')" class="cursor-pointer">
                    Name
                    <i class="fas fa-sort ms-1"></i>
                  </th>
                  <th>Email</th>
                  <th>Role</th>

                  <th>Status</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="user in filteredUsers" :key="user.id" class="align-middle">
                  <td>
                    <input 
                      type="checkbox" 
                      v-model="selectedUsers"
                      :value="user.id"
                      class="form-check-input"
                    >
                  </td>
                  <td>
                    <div class="d-flex align-items-center">
                      <img 
                        v-if="user.profile_picture"
                        :src="user.profile_picture" 
                        class="rounded-circle me-2"
                        width="32" 
                        height="32"
                        alt="Profile"
                      >
                      <div class="avatar-placeholder me-2" v-else>
                        {{ user.first_name?.charAt(0) || user.username.charAt(0) }}
                      </div>
                      <strong>{{ user.username }}</strong>
                    </div>
                  </td>
                  <td>
                    {{ user.first_name }} {{ user.last_name }}
                    <small v-if="user.student_id" class="text-muted d-block">
                      ID: {{ user.student_id }}
                    </small>
                  </td>
                  <td>{{ user.email }}</td>
                  <td>
                    <span :class="getRoleBadgeClass(user.role)">
                      {{ formatRole(user.role) }}
                    </span>
                  </td>

                  <td>
                    <span :class="user.is_active ? 'badge bg-success' : 'badge bg-danger'">
                      {{ user.is_active ? 'Active' : 'Inactive' }}
                    </span>
                  </td>
                  <td>{{ formatDate(user.created_at) }}</td>
                  <td>
                    <div class="btn-group" role="group">
                      <button 
                        @click="viewUser(user)" 
                        class="btn btn-sm btn-outline-info"
                        title="View Details"
                      >
                        <i class="fas fa-eye"></i>
                      </button>
                      <button 
                        v-if="canEditUser(user)"
                        @click="editUser(user)" 
                        class="btn btn-sm btn-outline-warning"
                        title="Edit User"
                      >
                        <i class="fas fa-edit"></i>
                      </button>
                      <button 
                        v-if="canDeleteUser(user)"
                        @click="deleteUser(user)" 
                        class="btn btn-sm btn-outline-danger"
                        title="Delete User"
                      >
                        <i class="fas fa-trash"></i>
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Loading State -->
          <div v-if="isLoading" class="text-center py-5">
            <div class="spinner-border text-primary mb-3" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
            <h5 class="text-muted">Loading users...</h5>
          </div>

          <!-- Empty State -->
          <div v-else-if="filteredUsers.length === 0" class="text-center py-5">
            <i class="fas fa-users fa-3x text-muted mb-3"></i>
            <h5 class="text-muted">No users found</h5>
            <p class="text-muted">Try adjusting your filters or search terms</p>
          </div>

          <!-- Pagination -->
          <nav v-if="totalPages > 1" class="mt-4">
            <ul class="pagination justify-content-center">
              <li class="page-item" :class="{ disabled: currentPage === 1 }">
                <a class="page-link" href="#" @click.prevent="changePage(currentPage - 1)">
                  Previous
                </a>
              </li>
              <li 
                v-for="page in visiblePages" 
                :key="page"
                class="page-item"
                :class="{ active: page === currentPage }"
              >
                <a class="page-link" href="#" @click.prevent="changePage(page)">
                  {{ page }}
                </a>
              </li>
              <li class="page-item" :class="{ disabled: currentPage === totalPages }">
                <a class="page-link" href="#" @click.prevent="changePage(currentPage + 1)">
                  Next
                </a>
              </li>
            </ul>
          </nav>
        </div>
      </div>

      <!-- Bulk Actions -->
      <div v-if="selectedUsers.length > 0" class="card mt-3">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-center">
            <span class="text-muted">
              {{ selectedUsers.length }} user(s) selected
            </span>
            <div class="btn-group">
              <button 
                @click="bulkActivate" 
                class="btn btn-sm btn-success"
              >
                <i class="fas fa-check me-1"></i>Activate
              </button>
              <button 
                @click="bulkDeactivate" 
                class="btn btn-sm btn-warning"
              >
                <i class="fas fa-ban me-1"></i>Deactivate
              </button>
              <button 
                @click="bulkDelete" 
                class="btn btn-sm btn-danger"
              >
                <i class="fas fa-trash me-1"></i>Delete
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- User Detail Modal -->
    <div class="modal fade" id="userDetailModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">User Details</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body" v-if="selectedUserDetail">
            <div class="row">
              <div class="col-md-4 text-center">
                <img 
                  v-if="selectedUserDetail.profile_picture"
                  :src="selectedUserDetail.profile_picture" 
                  class="rounded-circle mb-3"
                  width="120" 
                  height="120"
                  alt="Profile"
                >
                <div class="avatar-placeholder-large mb-3" v-else>
                  {{ selectedUserDetail.first_name?.charAt(0) || selectedUserDetail.username.charAt(0) }}
                </div>
                <h5>{{ selectedUserDetail.first_name }} {{ selectedUserDetail.last_name }}</h5>
                <span :class="getRoleBadgeClass(selectedUserDetail.role)">
                  {{ formatRole(selectedUserDetail.role) }}
                </span>
              </div>
              <div class="col-md-8">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Username</label>
                    <p>{{ selectedUserDetail.username }}</p>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Email</label>
                    <p>{{ selectedUserDetail.email }}</p>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Phone</label>
                    <p>{{ selectedUserDetail.phone || 'Not provided' }}</p>
                  </div>

                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Student ID</label>
                    <p>{{ selectedUserDetail.student_id || 'Not provided' }}</p>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Supervisor</label>
                    <p>{{ selectedUserDetail.supervisor ? selectedUserDetail.supervisor.username : 'Not assigned' }}</p>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Status</label>
                    <span :class="selectedUserDetail.is_active ? 'badge bg-success' : 'badge bg-danger'">
                      {{ selectedUserDetail.is_active ? 'Active' : 'Inactive' }}
                    </span>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label fw-bold">Created</label>
                    <p>{{ formatDate(selectedUserDetail.created_at) }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button 
              v-if="canEditUser(selectedUserDetail)"
              @click="editUser(selectedUserDetail)" 
              class="btn btn-primary"
            >
              Edit User
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit User Modal -->
    <div class="modal fade" id="userFormModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ isEditing ? 'Edit User' : 'Create New User' }}
            </h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="saveUser">
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Username *</label>
                  <input 
                    v-model="userForm.username" 
                    type="text" 
                    class="form-control"
                    :class="{ 'is-invalid': errors.username }"
                    :disabled="isEditing"
                    required
                  >
                  <div class="invalid-feedback">{{ errors.username }}</div>
                  <small class="form-text text-muted" v-if="isEditing">
                    Username cannot be changed after creation
                  </small>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Email *</label>
                  <input 
                    v-model="userForm.email" 
                    type="email" 
                    class="form-control"
                    :class="{ 'is-invalid': errors.email }"
                    required
                  >
                  <div class="invalid-feedback">{{ errors.email }}</div>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">First Name</label>
                  <input 
                    v-model="userForm.first_name" 
                    type="text" 
                    class="form-control"
                  >
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Last Name</label>
                  <input 
                    v-model="userForm.last_name" 
                    type="text" 
                    class="form-control"
                  >
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Phone</label>
                  <input 
                    v-model="userForm.phone" 
                    type="tel" 
                    class="form-control"
                  >
                </div>

                <div class="col-md-6 mb-3">
                  <label class="form-label">Role *</label>
                  <select 
                    v-model="userForm.role" 
                    class="form-select"
                    :class="{ 'is-invalid': errors.role }"
                    @change="onRoleChange"
                    required
                  >
                    <option value="">Select Role</option>
                    <option value="admin">Admin</option>
                    <option value="supervisor">Supervisor</option>
                    <option value="intern">Intern</option>
                  </select>
                  <div class="invalid-feedback">{{ errors.role }}</div>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Student ID</label>
                  <input 
                    v-model="userForm.student_id" 
                    type="text" 
                    class="form-control"
                  >
                </div>
                <div class="col-md-6 mb-3" v-if="userForm.role === 'intern'">
                  <label class="form-label">Supervisor *</label>
                  <select 
                    v-model="userForm.supervisor" 
                    class="form-select"
                    :class="{ 'is-invalid': errors.supervisor }"
                  >
                    <option value="">Select Supervisor</option>
                    <option 
                      v-for="supervisor in availableSupervisors" 
                      :key="supervisor.id" 
                      :value="supervisor.id"
                    >
                      {{ supervisor.first_name }} {{ supervisor.last_name }}
                    </option>
                  </select>
                  <div class="invalid-feedback">{{ errors.supervisor }}</div>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Password {{ isEditing ? '(leave blank to keep current)' : '*' }}</label>
                  <input 
                    v-model="userForm.password" 
                    type="password" 
                    class="form-control"
                    :required="!isEditing"
                  >
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Confirm Password {{ isEditing ? '(leave blank to keep current)' : '*' }}</label>
                  <input 
                    v-model="userForm.password_confirm" 
                    type="password" 
                    class="form-control"
                    :required="!isEditing"
                  >
                </div>
                <div class="col-12 mb-3">
                  <div class="form-check">
                    <input 
                      v-model="userForm.is_active" 
                      type="checkbox" 
                      class="form-check-input"
                      id="isActive"
                    >
                    <label class="form-check-label" for="isActive">
                      User is active
                    </label>
                  </div>
                </div>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeModal">Cancel</button>
            <button 
              @click="saveUser" 
              class="btn btn-primary"
              :disabled="isSaving"
            >
              <span v-if="isSaving" class="spinner-border spinner-border-sm me-1"></span>
              {{ isEditing ? 'Update' : 'Create' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap'
import { userAPI, analyticsAPI } from '@/services/api'

export default {
  name: 'Users',
  data() {
    return {
      users: [],
      filteredUsers: [],
      selectedUsers: [],
      selectAll: false,
      selectedUserDetail: null,
      showCreateModal: false,
      isEditing: false,
      isSaving: false,
      currentPage: 1,
      itemsPerPage: 20,
      totalPages: 1,
      filters: {
        search: '',
        role: '',
        status: ''
      },
      userForm: {
        username: '',
        email: '',
        first_name: '',
        last_name: '',
        phone: '',
        role: '',
        student_id: '',
        supervisor: '',
        password: '',
        password_confirm: '',
        is_active: true
      },
      errors: {},

      availableSupervisors: [],
      searchTimeout: null,
      backendStats: null,
      isLoading: false
    }
  },
  computed: {
    stats() {
      // Use backend stats if available, otherwise fallback to computed stats
      if (this.backendStats) {
        return {
          total: this.backendStats.total || 0,
          active: this.backendStats.active || 0,
          interns: this.backendStats.by_role?.intern || 0,
          supervisors: this.backendStats.by_role?.supervisor || 0
        }
      }
      
      // Fallback to computed stats from users array
      // Ensure users is an array before using array methods
      if (!Array.isArray(this.users)) {
        return {
          total: 0,
          active: 0,
          interns: 0,
          supervisors: 0
        }
      }
      
      return {
        total: this.users.length,
        active: this.users.filter(u => u.is_active).length,
        interns: this.users.filter(u => u.role === 'intern').length,
        supervisors: this.users.filter(u => u.role === 'supervisor').length
      }
    },
    canCreateUsers() {
      return this.$store.getters['auth/user']?.role === 'admin'
    }
  },
  async mounted() {
    // Debug: Check if toast is available
    console.log('Toast available:', !!this.$toast)
    console.log('Toast methods:', this.$toast ? Object.keys(this.$toast) : 'Not available')
    
    await this.loadUsers()
    await this.loadSupervisors()
    await this.loadUserStats()
    this.setupModals()
  },
  methods: {
    async loadUsers() {
      try {
        this.isLoading = true
        const response = await userAPI.getUsers()
        // Handle paginated response format
        if (response.data && response.data.results) {
          this.users = response.data.results
        } else {
          this.users = response.data || []
        }
        this.applyFilters()
        this.calculatePagination()
      } catch (error) {
        console.error('Error loading users:', error)
        this.$toast.error('Failed to load users')
      } finally {
        this.isLoading = false
      }
    },
    async loadSupervisors() {
      try {
        const response = await userAPI.getUsers({ role: 'supervisor' })
        // Handle paginated response format
        let supervisors = []
        if (response.data && response.data.results) {
          supervisors = response.data.results
        } else {
          supervisors = response.data || []
        }
        this.availableSupervisors = supervisors.filter(s => s.is_active)
      } catch (error) {
        console.error('Error loading supervisors:', error)
      }
    },
    async loadUserStats() {
      try {
        const response = await analyticsAPI.getGeneralUserStats()
        // Update stats with backend data if available
        if (response.data) {
          this.backendStats = response.data
        }
      } catch (error) {
        console.error('Error loading user stats:', error)
        // Fallback to computed stats
      }
    },
    setupModals() {
      // Initialize Bootstrap modals
      this.userDetailModal = new Modal(document.getElementById('userDetailModal'))
      this.userFormModal = new Modal(document.getElementById('userFormModal'))
    },
    applyFilters() {
      // Ensure users is always an array
      if (!Array.isArray(this.users)) {
        this.users = []
        this.filteredUsers = []
        return
      }
      
      let filtered = [...this.users]
      
      // Search filter
      if (this.filters.search) {
        const searchTerm = this.filters.search.toLowerCase()
        filtered = filtered.filter(user => 
          user.username.toLowerCase().includes(searchTerm) ||
          user.email.toLowerCase().includes(searchTerm) ||
          (user.first_name && user.first_name.toLowerCase().includes(searchTerm)) ||
          (user.last_name && user.last_name.toLowerCase().includes(searchTerm)) ||
          (user.student_id && user.student_id.toLowerCase().includes(searchTerm))
        )
      }
      
      // Role filter
      if (this.filters.role) {
        filtered = filtered.filter(user => user.role === this.filters.role)
      }
      
      
      
      // Status filter
      if (this.filters.status !== '') {
        const isActive = this.filters.status === 'true'
        filtered = filtered.filter(user => user.is_active === isActive)
      }
      
      this.filteredUsers = filtered
      this.calculatePagination()
    },
    clearFilters() {
      this.filters = {
        search: '',
        role: '',
        department: '',
        status: ''
      }
      this.applyFilters()
    },
    debounceSearch() {
      clearTimeout(this.searchTimeout)
      this.searchTimeout = setTimeout(() => {
        this.applyFilters()
      }, 300)
    },
    sortBy(field) {
      this.filteredUsers.sort((a, b) => {
        const aVal = a[field] || ''
        const bVal = b[field] || ''
        return aVal.localeCompare(bVal)
      })
    },
    calculatePagination() {
      this.totalPages = Math.ceil(this.filteredUsers.length / this.itemsPerPage)
      this.currentPage = 1
    },
    changePage(page) {
      if (page >= 1 && page <= this.totalPages) {
        this.currentPage = page
      }
    },
    get visiblePages() {
      const pages = []
      const start = Math.max(1, this.currentPage - 2)
      const end = Math.min(this.totalPages, this.currentPage + 2)
      
      for (let i = start; i <= end; i++) {
        pages.push(i)
      }
      return pages
    },
    toggleSelectAll() {
      if (this.selectAll) {
        this.selectedUsers = this.filteredUsers.map(user => user.id)
      } else {
        this.selectedUsers = []
      }
    },
    viewUser(user) {
      this.selectedUserDetail = user
      this.userDetailModal.show()
    },
    editUser(user) {
      this.isEditing = true
      this.userForm = { ...user }
      this.userForm.password = ''
      this.userForm.password_confirm = ''
      this.userFormModal.show()
    },
    async deleteUser(user) {
      if (confirm(`Are you sure you want to delete user "${user.username}"?`)) {
        try {
          const response = await userAPI.deleteUser(user.id)
          console.log('User deleted successfully, response:', response)
          await this.loadUsers()
        } catch (error) {
          console.error('Error deleting user:', error)
        }
      }
    },
    async saveUser() {
      this.errors = {}
      
      // Validation
      if (this.userForm.password !== this.userForm.password_confirm) {
        this.errors.password_confirm = 'Passwords do not match'
        return
      }
      
      if (!this.isEditing && !this.userForm.password) {
        this.errors.password = 'Password is required'
        return
      }
      
      // Additional validation
      if (this.userForm.role === 'intern' && !this.userForm.supervisor) {
        this.errors.supervisor = 'Supervisor is required for interns'
        return
      }
      
      this.isSaving = true
      
      try {
        if (this.isEditing) {
          const updateData = { ...this.userForm }
          if (!updateData.password) {
            delete updateData.password
            delete updateData.password_confirm
          }
          await userAPI.updateUser(this.userForm.id, updateData)
          this.$toast.success('User updated successfully')
        } else {
          await userAPI.createUser(this.userForm)
          this.$toast.success('User created successfully')
        }
        
        this.userFormModal.hide()
        await this.loadUsers()
        await this.loadUserStats()
        this.resetForm()
      } catch (error) {
        console.error('Error saving user:', error)
        if (error.response?.data) {
          this.errors = error.response.data
        } else {
          this.$toast.error('Failed to save user')
        }
      } finally {
        this.isSaving = false
      }
    },
    resetForm() {
      this.userForm = {
        username: '',
        email: '',
        first_name: '',
        last_name: '',
        phone: '',
        role: '',
        student_id: '',
        supervisor: '',
        password: '',
        password_confirm: '',
        is_active: true
      }
      this.errors = {}
      this.isEditing = false
    },
    closeModal() {
      this.userFormModal.hide()
      this.resetForm()
    },
    onRoleChange() {
      // Reset supervisor when role changes (only if not intern)
      if (this.userForm.role !== 'intern') {
        this.userForm.supervisor = ''
      }
      // Clear supervisor error if it exists
      if (this.errors.supervisor) {
        delete this.errors.supervisor
      }
    },
    async bulkActivate() {
      try {
        await Promise.all(
          this.selectedUsers.map(id => 
            userAPI.updateUser(id, { is_active: true })
          )
        )
        this.$toast.success(`${this.selectedUsers.length} users activated`)
        this.selectedUsers = []
        await this.loadUsers()
      } catch (error) {
        console.error('Error activating users:', error)
        this.$toast.error('Failed to activate users')
      }
    },
    async bulkDeactivate() {
      try {
        await Promise.all(
          this.selectedUsers.map(id => 
            userAPI.updateUser(id, { is_active: false })
          )
        )
        this.$toast.success(`${this.selectedUsers.length} users deactivated`)
        this.selectedUsers = []
        await this.loadUsers()
      } catch (error) {
        console.error('Error deactivating users:', error)
        this.$toast.error('Failed to deactivate users')
      }
    },
    async bulkDelete() {
      if (confirm(`Are you sure you want to delete ${this.selectedUsers.length} users?`)) {
        try {
          console.log('Starting bulk delete for users:', this.selectedUsers)
          
          // Delete all selected users
          const results = await Promise.all(
            this.selectedUsers.map(async (id) => {
              try {
                console.log(`Attempting to delete user ${id}`)
                const response = await userAPI.deleteUser(id)
                console.log(`Delete response for user ${id}:`, response)
                // Check if deletion was successful (204 No Content means success)
                const success = response.status === 204
                console.log(`User ${id} deletion success:`, success)
                return success
              } catch (error) {
                console.error(`Error deleting user ${id}:`, error)
                return false
              }
            })
          )
          
          console.log('All delete operations completed. Results:', results)
          const successCount = results.filter(Boolean).length
          console.log('Success count:', successCount)
          
          if (successCount > 0) {
            console.log(`${successCount} users deleted successfully`)
            this.selectedUsers = []
            await this.loadUsers()
            await this.loadUserStats() // Refresh stats after deletion
          } else {
            console.error('Failed to delete any users')
          }
        } catch (error) {
          console.error('Error in bulk delete operation:', error)
        }
      }
    },

    canEditUser(user) {
      const currentUser = this.$store.getters['auth/user']
      return currentUser?.role === 'admin' || 
             (currentUser?.role === 'supervisor' && user.role === 'intern')
    },
    canDeleteUser(user) {
      const currentUser = this.$store.getters['auth/user']
      return currentUser?.role === 'admin' && user.role !== 'admin'
    },
    formatRole(role) {
      const roleMap = {
        admin: 'Administrator',
        supervisor: 'Supervisor',
        intern: 'Intern'
      }
      return roleMap[role] || role
    },
    getRoleBadgeClass(role) {
      const classMap = {
        admin: 'badge bg-danger',
        supervisor: 'badge bg-warning',
        intern: 'badge bg-info'
      }
      return classMap[role] || 'badge bg-secondary'
    },
    formatDate(dateString) {
      if (!dateString) return '-'
      return new Date(dateString).toLocaleDateString()
    }
  }
}
</script>

<style scoped>
.users-page {
  min-height: 100vh;
  background-color: #f8f9fa;
}

.cursor-pointer {
  cursor: pointer;
}

.cursor-pointer:hover {
  background-color: #f8f9fa;
}

.avatar-placeholder {
  width: 32px;
  height: 32px;
  background-color: #6c757d;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 14px;
}

.avatar-placeholder-large {
  width: 120px;
  height: 120px;
  background-color: #6c757d;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 48px;
}

.table th {
  border-top: none;
  font-weight: 600;
  color: #495057;
}

.table td {
  vertical-align: middle;
}

.btn-group .btn {
  margin-right: 2px;
}

.btn-group .btn:last-child {
  margin-right: 0;
}

.card {
  border: none;
  box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
}

.card-header {
  background-color: #fff;
  border-bottom: 1px solid #dee2e6;
}

.badge {
  font-size: 0.75em;
}

.pagination .page-link {
  color: #007bff;
}

.pagination .page-item.active .page-link {
  background-color: #007bff;
  border-color: #007bff;
}

.modal-header {
  background-color: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
}

.form-label {
  font-weight: 600;
  color: #495057;
}

.invalid-feedback {
  font-size: 0.875em;
}

.opacity-75 {
  opacity: 0.75;
}

.fa-spin {
  animation: fa-spin 2s infinite linear;
}

@keyframes fa-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.card-header {
  background-color: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
}

.form-text {
  font-size: 0.875em;
  color: #6c757d;
}
</style> 