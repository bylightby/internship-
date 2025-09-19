<template>
  <div class="dashboard">
    <div class="container-fluid">
      <!-- Welcome Section -->
      <div class="row mb-4">
        <div class="col-12">
          <div class="card bg-primary text-white">
            <div class="card-body">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="mb-2">
                    Welcome back, {{ currentUser?.first_name || currentUser?.username }}!
                  </h2>
                  <p class="mb-0">
                    Here's an overview of your tasks and progress
                  </p>
                </div>
                <div class="col-md-4 text-end">
                  <i class="fas fa-chart-line fa-3x opacity-75"></i>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Statistics Cards -->
      <div class="row mb-4">
        <div class="col-xl-3 col-md-6 mb-4">
          <div class="card border-left-primary shadow h-100 py-2">
            <div class="card-body">
              <div class="row no-gutters align-items-center">
                <div class="col mr-2">
                  <div class="text-xs font-weight-bold text-primary text-uppercase mb-1">
                    Total Tasks
                  </div>
                  <div class="h5 mb-0 font-weight-bold text-gray-800">
                    {{ dashboardData?.total_tasks || 0 }}
                  </div>
                </div>
                <div class="col-auto">
                  <i class="fas fa-tasks fa-2x text-gray-300"></i>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="col-xl-3 col-md-6 mb-4">
          <div class="card border-left-success shadow h-100 py-2">
            <div class="card-body">
              <div class="row no-gutters align-items-center">
                <div class="col mr-2">
                  <div class="text-xs font-weight-bold text-success text-uppercase mb-1">
                    Completed Tasks
                  </div>
                  <div class="h5 mb-0 font-weight-bold text-gray-800">
                    {{ dashboardData?.completed_tasks || 0 }}
                  </div>
                </div>
                <div class="col-auto">
                  <i class="fas fa-check-circle fa-2x text-gray-300"></i>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="col-xl-3 col-md-6 mb-4">
          <div class="card border-left-warning shadow h-100 py-2">
            <div class="card-body">
              <div class="row no-gutters align-items-center">
                <div class="col mr-2">
                  <div class="text-xs font-weight-bold text-warning text-uppercase mb-1">
                    Pending Tasks
                  </div>
                  <div class="h5 mb-0 font-weight-bold text-gray-800">
                    {{ dashboardData?.pending_tasks || 0 }}
                  </div>
                </div>
                <div class="col-auto">
                  <i class="fas fa-clock fa-2x text-gray-300"></i>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="col-xl-3 col-md-6 mb-4">
          <div class="card border-left-danger shadow h-100 py-2">
            <div class="card-body">
              <div class="row no-gutters align-items-center">
                <div class="col mr-2">
                  <div class="text-xs font-weight-bold text-danger text-uppercase mb-1">
                    Overdue Tasks
                  </div>
                  <div class="h5 mb-0 font-weight-bold text-gray-800">
                    {{ dashboardData?.overdue_tasks || 0 }}
                  </div>
                </div>
                <div class="col-auto">
                  <i class="fas fa-exclamation-triangle fa-2x text-gray-300"></i>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Progress and Charts -->
      <div class="row mb-4">
        <div class="col-xl-8 col-lg-7">
          <div class="card shadow mb-4">
            <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between">
              <h6 class="m-0 font-weight-bold text-primary">Task Completion Progress</h6>
            </div>
            <div class="card-body">
              <div class="chart-area">
                <canvas ref="progressChart"></canvas>
              </div>
            </div>
          </div>
        </div>

        <div class="col-xl-4 col-lg-5">
          <div class="card shadow mb-4">
            <div class="card-header py-3">
              <h6 class="m-0 font-weight-bold text-primary">Task Status Distribution</h6>
            </div>
            <div class="card-body">
              <div class="chart-pie">
                <canvas ref="statusChart"></canvas>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent Tasks and Upcoming Deadlines -->
      <div class="row">
        <div class="col-lg-6 mb-4">
          <div class="card shadow mb-4">
            <div class="card-header py-3">
              <h6 class="m-0 font-weight-bold text-primary">Recent Tasks</h6>
            </div>
            <div class="card-body">
              <div v-if="dashboardData?.recent_tasks?.length" class="list-group list-group-flush">
                <div
                  v-for="task in dashboardData.recent_tasks"
                  :key="task.id"
                  class="list-group-item d-flex justify-content-between align-items-center"
                >
                  <div>
                    <h6 class="mb-1">{{ task.title }}</h6>
                    <small class="text-muted">
                      Assigned to {{ task.assigned_to_name }}
                    </small>
                  </div>
                  <span :class="getStatusBadgeClass(task.status)">
                    {{ getStatusLabel(task.status) }}
                  </span>
                </div>
              </div>
              <div v-else class="text-center text-muted">
                <i class="fas fa-inbox fa-3x mb-3"></i>
                <p>No recent tasks</p>
              </div>
            </div>
          </div>
        </div>

        <div class="col-lg-6 mb-4">
          <div class="card shadow mb-4">
            <div class="card-header py-3">
              <h6 class="m-0 font-weight-bold text-primary">Upcoming Deadlines</h6>
            </div>
            <div class="card-body">
              <div v-if="dashboardData?.upcoming_deadlines?.length" class="list-group list-group-flush">
                <div
                  v-for="task in dashboardData.upcoming_deadlines"
                  :key="task.id"
                  class="list-group-item d-flex justify-content-between align-items-center"
                >
                  <div>
                    <h6 class="mb-1">{{ task.title }}</h6>
                    <small class="text-muted">
                      Due: {{ formatDate(task.due_date) }}
                    </small>
                  </div>
                  <span :class="getPriorityBadgeClass(task.priority)">
                    {{ getPriorityLabel(task.priority) }}
                  </span>
                </div>
              </div>
              <div v-else class="text-center text-muted">
                <i class="fas fa-calendar fa-3x mb-3"></i>
                <p>No upcoming deadlines</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useStore } from 'vuex'
import { Chart, registerables } from 'chart.js'
import moment from 'moment'
import { useRouter } from 'vue-router'

Chart.register(...registerables)

export default {
  name: 'Dashboard',
  setup() {
    const store = useStore()
    const router = useRouter()
    const progressChart = ref(null)
    const statusChart = ref(null)

    const currentUser = computed(() => store.state.auth.user)
    const dashboardData = computed(() => store.state.analytics.dashboardData)
    const isLoading = computed(() => store.state.analytics.isLoading)

    const getStatusBadgeClass = (status) => {
      const classes = {
        pending: 'badge bg-warning',
        in_progress: 'badge bg-info',
        completed: 'badge bg-success',
        cancelled: 'badge bg-secondary',
        on_hold: 'badge bg-dark'
      }
      return classes[status] || 'badge bg-secondary'
    }

    const getStatusLabel = (status) => {
      const labels = {
        pending: 'Pending',
        in_progress: 'In Progress',
        completed: 'Completed',
        cancelled: 'Cancelled',
        on_hold: 'On Hold'
      }
      return labels[status] || status
    }

    const getPriorityBadgeClass = (priority) => {
      const classes = {
        low: 'badge bg-success',
        medium: 'badge bg-warning',
        high: 'badge bg-danger',
        urgent: 'badge bg-danger'
      }
      return classes[priority] || 'badge bg-secondary'
    }

    const getPriorityLabel = (priority) => {
      const labels = {
        low: 'Low',
        medium: 'Medium',
        high: 'High',
        urgent: 'Urgent'
      }
      return labels[priority] || priority
    }

    const formatDate = (date) => {
      return moment(date).format('MMM DD, YYYY')
    }

    const createProgressChart = () => {
      const ctx = progressChart.value.getContext('2d')
      new Chart(ctx, {
        type: 'line',
        data: {
          labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
          datasets: [{
            label: 'Completed Tasks',
            data: [12, 19, 3, 5, 2, 3],
            borderColor: 'rgb(75, 192, 192)',
            tension: 0.1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    }

    const createStatusChart = () => {
      const ctx = statusChart.value.getContext('2d')
      const statusData = dashboardData.value?.tasks_by_status || {}
      
      new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: Object.keys(statusData).map(key => getStatusLabel(key)),
          datasets: [{
            data: Object.values(statusData),
            backgroundColor: [
              '#FF6384',
              '#36A2EB',
              '#FFCE56',
              '#4BC0C0',
              '#9966FF'
            ]
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false
        }
      })
    }



    onMounted(async () => {
      try {
        console.log('=== DASHBOARD COMPONENT DEBUG ===')
        console.log('Dashboard component mounted')
        console.log('Current user:', currentUser.value)
        
        await store.dispatch('analytics/fetchDashboardData')
        
        console.log('Dashboard data after fetch:', dashboardData.value)
        
        // Create charts after data is loaded
        setTimeout(() => {
          if (progressChart.value) createProgressChart()
          if (statusChart.value) createStatusChart()
        }, 100)
      } catch (error) {
        console.error('Error loading dashboard data:', error)
      }
    })

          return {
        currentUser,
        dashboardData,
        isLoading,
        progressChart,
        statusChart,
        getStatusBadgeClass,
        getStatusLabel,
        getPriorityBadgeClass,
        getPriorityLabel,
        formatDate,
      }
  }
}
</script>

<style scoped>
.dashboard {
  padding: 20px 0;
}

.border-left-primary {
  border-left: 0.25rem solid #4e73df !important;
}

.border-left-success {
  border-left: 0.25rem solid #1cc88a !important;
}

.border-left-warning {
  border-left: 0.25rem solid #f6c23e !important;
}

.border-left-danger {
  border-left: 0.25rem solid #e74a3b !important;
}

.text-xs {
  font-size: 0.7rem;
}

.text-gray-800 {
  color: #5a5c69 !important;
}

.text-gray-300 {
  color: #dddfeb !important;
}

.chart-area {
  position: relative;
  height: 20rem;
  width: 100%;
}

.chart-pie {
  position: relative;
  height: 15rem;
  width: 100%;
}

.list-group-item {
  border: none;
  border-bottom: 1px solid #e3e6f0;
}

.list-group-item:last-child {
  border-bottom: none;
}

.badge {
  font-size: 0.75rem;
}
</style> 