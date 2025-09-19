<template>
  <div class="user-detail">
    <div class="container mt-4">
      <div class="card">
        <div class="card-header">
          <h3>User Details</h3>
        </div>
        <div class="card-body">
          <div v-if="user">
            <h4>{{ user.username }}</h4>
            <p><strong>Email:</strong> {{ user.email }}</p>
            <p><strong>Role:</strong> {{ user.role }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UserDetail',
  data() {
    return {
      user: null
    }
  },
  mounted() {
    this.user = {
      id: 1,
      username: 'admin',
      email: 'admin@example.com',
      role: 'Admin'
    }
  }
}
</script> 