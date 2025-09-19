<template>
  <div class="home">
    <!-- Hero Section -->
    <div class="hero-section">
      <div class="container">
        <div class="row align-items-center min-vh-100">
          <div class="col-lg-6">
            <h1 class="display-4 fw-bold text-white mb-4">
              Intern Tracking System
            </h1>
            <p class="lead text-white-50 mb-4">
              Streamline your internship program with our comprehensive tracking solution. 
              Monitor progress, assign tasks, and generate insights with ease.
            </p>
            <div class="d-flex gap-3">
              <router-link 
                v-if="!isAuthenticated" 
                to="/login" 
                class="btn btn-primary btn-lg"
              >
                <i class="fas fa-sign-in-alt me-2"></i>
                Get Started
              </router-link>
              <router-link 
                v-else 
                to="/dashboard" 
                class="btn btn-primary btn-lg"
              >
                <i class="fas fa-tachometer-alt me-2"></i>
                Go to Dashboard
              </router-link>
              <a href="#features" class="btn btn-outline-light btn-lg">
                <i class="fas fa-info-circle me-2"></i>
                Learn More
              </a>
            </div>
          </div>
          <div class="col-lg-6 text-center">
            <i class="fas fa-tasks fa-10x text-white-50"></i>
          </div>
        </div>
      </div>
    </div>

    <!-- Features Section -->
    <section id="features" class="py-5">
      <div class="container">
        <div class="row text-center mb-5">
          <div class="col-12">
            <h2 class="display-5 fw-bold">Key Features</h2>
            <p class="lead text-muted">
              Everything you need to manage your internship program effectively
            </p>
          </div>
        </div>

        <div class="row g-4">
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="fas fa-users fa-3x text-primary"></i>
                </div>
                <h5 class="card-title">User Management</h5>
                <p class="card-text text-muted">
                  Manage administrators, supervisors, and interns with role-based access control.
                </p>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="fas fa-tasks fa-3x text-success"></i>
                </div>
                <h5 class="card-title">Task Management</h5>
                <p class="card-text text-muted">
                  Create, assign, and track tasks with real-time progress updates and status management.
                </p>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="fas fa-chart-bar fa-3x text-info"></i>
                </div>
                <h5 class="card-title">Analytics & Reports</h5>
                <p class="card-text text-muted">
                  Generate comprehensive reports and visualize data with interactive charts and graphs.
                </p>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="fas fa-bell fa-3x text-warning"></i>
                </div>
                <h5 class="card-title">Notifications</h5>
                <p class="card-text text-muted">
                  Stay updated with real-time notifications for task assignments and deadline reminders.
                </p>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="fas fa-file-pdf fa-3x text-danger"></i>
                </div>
                <h5 class="card-title">PDF Export</h5>
                <p class="card-text text-muted">
                  Export reports and task summaries in PDF format for easy sharing and documentation.
                </p>
              </div>
            </div>
          </div>

          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="fas fa-mobile-alt fa-3x text-secondary"></i>
                </div>
                <h5 class="card-title">Responsive Design</h5>
                <p class="card-text text-muted">
                  Access the system from any device with our mobile-friendly responsive interface.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Technology Stack -->
    <section class="py-5 bg-light">
      <div class="container">
        <div class="row text-center mb-5">
          <div class="col-12">
            <h2 class="display-5 fw-bold">Built with Modern Technologies</h2>
            <p class="lead text-muted">
              Leveraging the latest web technologies for optimal performance and user experience
            </p>
          </div>
        </div>

        <div class="row g-4 justify-content-center">
          <div class="col-md-2 col-4 text-center">
            <div class="tech-item">
              <i class="fab fa-vuejs fa-3x text-success mb-2"></i>
              <h6>Vue.js 3</h6>
            </div>
          </div>
          <div class="col-md-2 col-4 text-center">
            <div class="tech-item">
              <i class="fab fa-python fa-3x text-primary mb-2"></i>
              <h6>Django</h6>
            </div>
          </div>
          <div class="col-md-2 col-4 text-center">
            <div class="tech-item">
              <i class="fas fa-database fa-3x text-info mb-2"></i>
              <h6>PostgreSQL</h6>
            </div>
          </div>
          <div class="col-md-2 col-4 text-center">
            <div class="tech-item">
              <i class="fab fa-bootstrap fa-3x text-purple mb-2"></i>
              <h6>Bootstrap 5</h6>
            </div>
          </div>
          <div class="col-md-2 col-4 text-center">
            <div class="tech-item">
              <i class="fas fa-chart-line fa-3x text-warning mb-2"></i>
              <h6>Chart.js</h6>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="py-5 bg-primary text-white">
      <div class="container text-center">
        <h2 class="display-5 fw-bold mb-4">Ready to Get Started?</h2>
        <p class="lead mb-4">
          Join educational institutions worldwide in streamlining their internship programs
        </p>
        <router-link 
          v-if="!isAuthenticated" 
          to="/register" 
          class="btn btn-light btn-lg"
        >
          <i class="fas fa-user-plus me-2"></i>
          Create Account
        </router-link>
        <router-link 
          v-else 
          to="/dashboard" 
          class="btn btn-light btn-lg"
        >
          <i class="fas fa-tachometer-alt me-2"></i>
          Access Dashboard
        </router-link>
      </div>
    </section>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useStore } from 'vuex'

export default {
  name: 'Home',
  setup() {
    const store = useStore()
    const isAuthenticated = computed(() => store.getters['auth/isAuthenticated'])

    return {
      isAuthenticated
    }
  }
}
</script>

<style scoped>
.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  display: flex;
  align-items: center;
}

.feature-icon {
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tech-item {
  padding: 20px;
  transition: transform 0.3s ease;
}

.tech-item:hover {
  transform: translateY(-5px);
}

.text-purple {
  color: #6f42c1 !important;
}

.card {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 25px rgba(0,0,0,0.1) !important;
}

.btn {
  transition: all 0.3s ease;
}

.btn:hover {
  transform: translateY(-2px);
}
</style> 