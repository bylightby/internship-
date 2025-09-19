<template>
  <div class="profile">
    <!-- Header with Logout Button -->
    <div class="bg-primary text-white py-3 mb-4">
      <div class="container">
        <div class="row align-items-center">
          <div class="col-md-8">
            <h4 class="mb-0">
              <i class="fas fa-user me-2"></i>
              User Profile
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
      <div class="row">
        <div class="col-md-8">
          <div class="card">
            <div class="card-header">
              <h3>Profile</h3>
            </div>
            <div class="card-body">
              <form @submit.prevent="updateProfile">
                <div class="mb-3">
                  <label for="username" class="form-label">Username</label>
                  <input type="text" class="form-control" id="username" v-model="profile.username" />
                </div>
                <div class="mb-3">
                  <label for="email" class="form-label">Email</label>
                  <input type="email" class="form-control" id="email" v-model="profile.email" />
                </div>
                <div class="mb-3">
                  <label for="role" class="form-label">Role</label>
                  <input type="text" class="form-control" id="role" v-model="profile.role" readonly />
                </div>
                <button type="submit" class="btn btn-primary">Update Profile</button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Profile',
  data() {
    return {
      profile: {
        username: 'elfyldrm',
        email: 'elfyldrm@example.com',
        role: 'Admin'
      }
    }
  },
  methods: {
    updateProfile() {
      console.log('Update profile:', this.profile)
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