<template>
  <div class="register-page">
    <div class="container mt-5">
      <div class="row justify-content-center">
        <div class="col-md-6">
          <div class="card">
            <div class="card-header">
              <h3 class="text-center">Register</h3>
            </div>
            <div class="card-body">
              <form @submit.prevent="handleRegister">
                <div class="mb-3">
                  <label for="username" class="form-label">Username</label>
                  <input
                    type="text"
                    class="form-control"
                    id="username"
                    v-model="form.username"
                    required
                  />
                </div>
                <div class="mb-3">
                  <label for="email" class="form-label">Email</label>
                  <input
                    type="email"
                    class="form-control"
                    id="email"
                    v-model="form.email"
                    required
                  />
                </div>
                <div class="mb-3">
                  <label for="password" class="form-label">Password</label>
                  <input
                    type="password"
                    class="form-control"
                    id="password"
                    v-model="form.password"
                    required
                  />
                </div>
                <div class="mb-3">
                  <label for="password_confirm" class="form-label">Confirm Password</label>
                  <input
                    type="password"
                    class="form-control"
                    id="password_confirm"
                    v-model="form.password_confirm"
                    required
                  />
                </div>
                <div class="mb-3">
                  <label for="role" class="form-label">Role</label>
                  <select class="form-control" id="role" v-model="form.role" required>
                    <option value="">Select Role</option>
                    <option value="intern">Intern</option>
                    <option value="supervisor">Supervisor</option>
                  </select>
                </div>
                <button type="submit" class="btn btn-primary w-100" :disabled="loading">
                  {{ loading ? 'Registering...' : 'Register' }}
                </button>
              </form>
              <div class="text-center mt-3">
                <router-link to="/login">Already have an account? Login</router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapActions } from 'vuex'

export default {
  name: 'Register',
  data() {
    return {
      form: {
        username: '',
        email: '',
        password: '',
        password_confirm: '',
        role: ''
      },
      loading: false
    }
  },
  methods: {
    ...mapActions('auth', ['register']),
    async handleRegister() {
      try {
        this.loading = true
        console.log('Register form data:', this.form)
        
        const result = await this.$store.dispatch('auth/register', this.form)
        console.log('Registration result:', result)
        
        // Registration successful - user is already logged in
        console.log('Registration successful, redirecting to dashboard...')
        this.$router.push('/dashboard')
      } catch (error) {
        console.error('Registration error:', error)
        
        // Simple error handling
        let errorMessage = 'Registration failed. Please try again.'
        
        if (error?.response?.data) {
          const data = error.response.data
          if (typeof data === 'string') {
            errorMessage = data
          } else if (data?.message) {
            errorMessage = data.message
          } else if (data?.detail) {
            errorMessage = data.detail
          }
        } else if (error?.message) {
          errorMessage = error.message
        }
        
        this.$toast.error(errorMessage)
      } finally {
        this.loading = false
      }
    }
  }
}
</script> 