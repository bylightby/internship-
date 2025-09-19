<template>
  <div class="login-container">
    <div class="row justify-content-center align-items-center min-vh-100">
      <div class="col-md-6 col-lg-4">
        <div class="card shadow-lg">
          <div class="card-body p-5">
            <div class="text-center mb-4">
              <h2 class="text-primary">
                <i class="fas fa-tasks me-2"></i>
                Intern Tracker
              </h2>
              <p class="text-muted">Sign in to your account</p>
            </div>

            <form @submit.prevent="handleLogin" v-if="!isLoading">
              <div class="mb-3">
                <label for="username" class="form-label">Username</label>
                <div class="input-group">
                  <span class="input-group-text">
                    <i class="fas fa-user"></i>
                  </span>
                  <input
                    type="text"
                    class="form-control"
                    id="username"
                    v-model="form.username"
                    :class="{ 'is-invalid': errors.username }"
                    placeholder="Enter your username"
                    required
                  />
                  <div class="invalid-feedback" v-if="errors.username">
                    {{ errors.username }}
                  </div>
                </div>
              </div>

              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <div class="input-group">
                  <span class="input-group-text">
                    <i class="fas fa-lock"></i>
                  </span>
                  <input
                    :type="showPassword ? 'text' : 'password'"
                    class="form-control"
                    id="password"
                    v-model="form.password"
                    :class="{ 'is-invalid': errors.password }"
                    placeholder="Enter your password"
                    required
                  />
                  <button
                    type="button"
                    class="btn btn-outline-secondary"
                    @click="showPassword = !showPassword"
                  >
                    <i :class="showPassword ? 'fas fa-eye-slash' : 'fas fa-eye'"></i>
                  </button>
                  <div class="invalid-feedback" v-if="errors.password">
                    {{ errors.password }}
                  </div>
                </div>
              </div>

              <div class="mb-3 form-check">
                <input
                  type="checkbox"
                  class="form-check-input"
                  id="rememberMe"
                  v-model="form.rememberMe"
                />
                <label class="form-check-label" for="rememberMe">
                  Remember me
                </label>
              </div>

              <button
                type="submit"
                class="btn btn-primary w-100 mb-3"
                :disabled="isLoading"
              >
                <i class="fas fa-sign-in-alt me-2"></i>
                Sign In
              </button>

              <div class="text-center">
                <p class="mb-0">
                  Don't have an account?
                  <router-link to="/register" class="text-decoration-none">
                    Register here
                  </router-link>
                </p>
              </div>
            </form>

            <div v-else class="text-center">
              <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
              </div>
              <p class="mt-3">Signing in...</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'

export default {
  name: 'Login',
  setup() {
    const store = useStore()
    const router = useRouter()
    const toast = useToast()

    const isLoading = ref(false)
    const showPassword = ref(false)
    const errors = reactive({})

    const form = reactive({
      username: '',
      password: '',
      rememberMe: false
    })

    const validateForm = () => {
      errors.username = ''
      errors.password = ''

      if (!form.username.trim()) {
        errors.username = 'Username is required'
      }

      if (!form.password) {
        errors.password = 'Password is required'
      } else if (form.password.length < 6) {
        errors.password = 'Password must be at least 6 characters'
      }

      return !errors.username && !errors.password
    }

    const handleLogin = async () => {
      if (!validateForm()) {
        return
      }

      isLoading.value = true
      errors.value = {}

      try {
        await store.dispatch('auth/login', {
          username: form.username,
          password: form.password
        })

        toast.success('Successfully logged in!')
        
        // Redirect based on user role
        const user = store.state.auth.user
        if (user.role === 'admin') {
          router.push('/dashboard')
        } else if (user.role === 'supervisor') {
          router.push('/dashboard')
        } else {
          router.push('/tasks')
        }
      } catch (error) {
        console.error('Login error:', error)
        
        if (error.response?.data) {
          const errorData = error.response.data
          
          if (errorData.username) {
            errors.username = errorData.username[0]
          } else if (errorData.password) {
            errors.password = errorData.password[0]
          } else if (errorData.non_field_errors) {
            toast.error(errorData.non_field_errors[0])
          } else {
            toast.error('Login failed. Please check your credentials.')
          }
        } else {
          toast.error('Network error. Please try again.')
        }
      } finally {
        isLoading.value = false
      }
    }

    return {
      form,
      errors,
      isLoading,
      showPassword,
      handleLogin
    }
  }
}
</script>

<style scoped>
.login-container {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

.card {
  border: none;
  border-radius: 15px;
}

.card-body {
  border-radius: 15px;
}

.form-control {
  border-radius: 8px;
  border: 1px solid #e1e5e9;
  padding: 12px 15px;
}

.form-control:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  padding: 12px;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.input-group-text {
  background-color: #f8f9fa;
  border: 1px solid #e1e5e9;
  border-right: none;
}

.input-group .form-control {
  border-left: none;
}

.input-group .form-control:focus {
  border-left: none;
}

.spinner-border {
  width: 3rem;
  height: 3rem;
}
</style> 