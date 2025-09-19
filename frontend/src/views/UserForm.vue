<template>
  <div class="user-form">
    <!-- Header with Logout Button -->
    <div class="bg-primary text-white py-3 mb-4">
      <div class="container">
        <div class="row align-items-center">
          <div class="col-md-8">
            <h4 class="mb-0">
              <i class="fas fa-user-plus me-2"></i>
              User Form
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
      <div class="card">
        <div class="card-header">
          <h3>User Form</h3>
        </div>
        <div class="card-body">
          <form @submit.prevent="saveUser">
            <div class="mb-3">
              <label for="username" class="form-label">Username</label>
              <input type="text" class="form-control" id="username" v-model="form.username" required />
            </div>
            <div class="mb-3">
              <label for="email" class="form-label">Email</label>
              <input type="email" class="form-control" id="email" v-model="form.email" required />
            </div>
            <div class="mb-3">
              <label for="role" class="form-label">Role</label>
              <select class="form-control" id="role" v-model="form.role" required>
                <option value="">Select Role</option>
                <option value="Admin">Admin</option>
                <option value="Supervisor">Supervisor</option>
                <option value="Intern">Intern</option>
              </select>
            </div>
            <button type="submit" class="btn btn-primary">Save User</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UserForm',
  data() {
    return {
      form: {
        username: '',
        email: '',
        role: ''
      }
    }
  },
  methods: {
    saveUser() {
      console.log('Save user:', this.form)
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
  }
}
</script> 