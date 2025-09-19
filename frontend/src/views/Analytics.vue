<template>
  <div class="analytics">
    <div class="container mt-4">
      <h2>Analytics Dashboard</h2>
      
      <!-- Loading State -->
      <div v-if="isLoading" class="text-center py-4">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="mt-2">Loading analytics data...</p>
      </div>
      
      <!-- Analytics Content -->
      <div v-else>
        <!-- Statistics Cards -->
        <div class="row mb-4">
          <div class="col-md-3">
            <div class="card text-center border-left-primary">
              <div class="card-body">
                <h5 class="card-title">Total Tasks</h5>
                <h2 class="text-primary">{{ stats.totalTasks }}</h2>
                <small class="text-muted">All tasks in the system</small>
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card text-center border-left-success">
              <div class="card-body">
                <h5 class="card-title">Completed</h5>
                <h2 class="text-success">{{ stats.completedTasks }}</h2>
                <small class="text-muted">{{ completionRate }}% completion rate</small>
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card text-center border-left-warning">
              <div class="card-body">
                <h5 class="card-title">In Progress</h5>
                <h2 class="text-warning">{{ stats.inProgressTasks }}</h2>
                <small class="text-muted">Currently active</small>
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card text-center border-left-info">
              <div class="card-body">
                <h5 class="card-title">Pending</h5>
                <h2 class="text-info">{{ stats.pendingTasks }}</h2>
                <small class="text-muted">Awaiting start</small>
              </div>
            </div>
          </div>
        </div>

        <!-- Additional Statistics -->
        <div class="row mb-4">
          <div class="col-md-3">
            <div class="card text-center border-left-danger">
              <div class="card-body">
                <h5 class="card-title">Overdue</h5>
                <h2 class="text-danger">{{ stats.overdueTasks }}</h2>
                <small class="text-muted">Past due date</small>
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card text-center border-left-secondary">
              <div class="card-body">
                <h5 class="card-title">On Hold</h5>
                <h2 class="text-secondary">{{ stats.onHoldTasks }}</h2>
                <small class="text-muted">Temporarily paused</small>
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card text-center border-left-dark">
              <div class="card-body">
                <h5 class="card-title">High Priority</h5>
                <h2 class="text-dark">{{ stats.highPriorityTasks }}</h2>
                <small class="text-muted">Urgent tasks</small>
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card text-center border-left-primary">
              <div class="card-body">
                <h5 class="card-title">This Week</h5>
                <h2 class="text-primary">{{ stats.thisWeekTasks }}</h2>
                <small class="text-muted">Due this week</small>
              </div>
            </div>
          </div>
        </div>

        <!-- Charts Row -->
        <div class="row mb-4">
          <div class="col-lg-8">
            <div class="card">
              <div class="card-header">
                <h5 class="mb-0">Task Status Distribution</h5>
              </div>
              <div class="card-body">
                <canvas ref="statusChart" height="300"></canvas>
              </div>
            </div>
          </div>
          <div class="col-lg-4">
            <div class="card">
              <div class="card-header">
                <h5 class="mb-0">Priority Breakdown</h5>
              </div>
              <div class="card-body">
                <canvas ref="priorityChart" height="300"></canvas>
              </div>
            </div>
          </div>
        </div>

        <!-- AI Analytics Section -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card">
              <div class="card-header d-flex justify-content-between align-items-center">
                <div>
                  <h5 class="mb-0">
                    <i class="fas fa-robot text-primary me-2"></i>
                    AI-Powered Insights
                  </h5>
                  <!-- Access Level Indicator -->
                  <div v-if="aiAnalytics && aiAnalytics.access_level" class="mt-1">
                    <small class="text-muted">
                      <i class="fas fa-eye me-1"></i>
                      <span v-if="aiAnalytics.access_level === 'admin_full'">
                        <span class="text-success">Full System Access</span> - Viewing all analytics
                      </span>
                      <span v-else-if="aiAnalytics.access_level === 'supervisor_team'">
                        <span class="text-info">Team Access</span> - Viewing team performance + system health
                      </span>
                      <span v-else-if="aiAnalytics.access_level === 'intern_personal'">
                        <span class="text-warning">Personal Access</span> - Viewing your own performance only
                      </span>
                    </small>
                  </div>
                </div>
                <button 
                  class="btn btn-sm btn-outline-primary" 
                  @click="refreshAIAnalytics"
                  :disabled="aiLoading"
                >
                  <span v-if="aiLoading" class="spinner-border spinner-border-sm me-1"></span>
                  <i class="fas fa-sync-alt me-1"></i>
                  Refresh AI Analysis
                </button>
              </div>
              <div class="card-body">
                <!-- AI Loading State -->
                <div v-if="aiLoading" class="text-center py-4">
                  <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">Loading AI insights...</span>
                  </div>
                  <p class="mt-2">AI is analyzing your data...</p>
                </div>

                <!-- AI Analytics Content -->
                <div v-else-if="aiAnalytics">
                  <!-- System Health Overview -->
                  <div class="row mb-4">
                    <!-- For Admins/Supervisors: Full System Health -->
                    <template v-if="aiAnalytics.access_level !== 'intern_personal'">
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1" :class="getHealthColor(aiAnalytics.system_health.overall_completion_rate)">
                            {{ aiAnalytics.system_health.overall_completion_rate }}%
                          </div>
                          <small class="text-muted">Overall Completion Rate</small>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-danger">
                            {{ aiAnalytics.system_health.overdue_rate }}%
                          </div>
                          <small class="text-muted">Overdue Rate</small>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-info">
                            {{ aiAnalytics.system_health.active_tasks }}
                          </div>
                          <small class="text-muted">Active Tasks</small>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-success">
                            {{ aiAnalytics.system_health.efficiency_score }}%
                          </div>
                          <small class="text-muted">Efficiency Score</small>
                        </div>
                      </div>
                    </template>
                    
                    <!-- For Interns: Personal Performance -->
                    <template v-else>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-info">
                            {{ aiAnalytics.system_health.personal_tasks }}
                          </div>
                          <small class="text-muted">Your Total Tasks</small>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-success">
                            {{ aiAnalytics.system_health.personal_completed }}
                          </div>
                          <small class="text-muted">Completed</small>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-warning">
                            {{ aiAnalytics.system_health.personal_in_progress }}
                          </div>
                          <small class="text-muted">In Progress</small>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="text-center">
                          <div class="h3 mb-1 text-danger">
                            {{ aiAnalytics.system_health.personal_overdue }}
                          </div>
                          <small class="text-muted">Overdue</small>
                        </div>
                      </div>
                    </template>
                  </div>
                  
                  <!-- Summary Cards -->
                  <div class="row mb-4">
                    <!-- For Admins/Supervisors: Full Summary -->
                    <template v-if="aiAnalytics.access_level !== 'intern_personal'">
                      <div class="col-md-3">
                        <div class="card border-primary">
                          <div class="card-body text-center">
                            <div class="h4 text-primary mb-1">{{ aiAnalytics.summary.total_tasks }}</div>
                            <small class="text-muted">Total Tasks</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="card border-success">
                          <div class="card-body text-center">
                            <div class="h4 text-success mb-1">{{ aiAnalytics.summary.completed_tasks }}</div>
                            <small class="text-muted">Completed Tasks</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="card border-danger">
                          <div class="card-body text-center">
                            <div class="h4 text-danger mb-1">{{ aiAnalytics.summary.overdue_tasks }}</div>
                            <small class="text-muted">Overdue Tasks</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="card border-info">
                          <div class="card-body text-center">
                            <div class="h4 text-info mb-1">{{ aiAnalytics.summary.active_tasks }}</div>
                            <small class="text-muted">Active Tasks</small>
                          </div>
                        </div>
                      </div>
                    </template>
                    
                    <!-- For Interns: Personal Summary -->
                    <template v-else>
                      <div class="col-md-3">
                        <div class="card border-primary">
                          <div class="card-body text-center">
                            <div class="h4 text-primary mb-1">{{ aiAnalytics.summary.total_tasks }}</div>
                            <small class="text-muted">System Total</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="card border-success">
                          <div class="card-body text-center">
                            <div class="h4 text-success mb-1">{{ aiAnalytics.summary.personal_completed }}</div>
                            <small class="text-muted">Your Completed</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="card border-danger">
                          <div class="card-body text-center">
                            <div class="h4 text-danger mb-1">{{ aiAnalytics.summary.personal_overdue }}</div>
                            <small class="text-muted">Your Overdue</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-3">
                        <div class="card border-warning">
                          <div class="card-body text-center">
                            <div class="h4 text-warning mb-1">{{ aiAnalytics.summary.personal_tasks }}</div>
                            <small class="text-muted">Your Total</small>
                          </div>
                        </div>
                      </div>
                    </template>
                  </div>

                  <!-- AI Recommendations -->
                  <div class="mb-4" v-if="aiAnalytics.recommendations.length > 0">
                    <h6 class="mb-3">
                      <i class="fas fa-lightbulb text-warning me-2"></i>
                      AI Recommendations
                    </h6>
                    <div class="row">
                      <div 
                        v-for="(rec, index) in aiAnalytics.recommendations" 
                        :key="index"
                        class="col-md-6 mb-3"
                      >
                        <div class="alert" :class="getRecommendationClass(rec.type)">
                          <div class="d-flex align-items-start">
                            <i :class="getRecommendationIcon(rec.type)" class="me-2 mt-1"></i>
                            <div>
                              <strong>{{ rec.message }}</strong>
                              <br>
                              <small class="text-muted">{{ rec.action }}</small>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- User Performance Table -->
                  <div class="mb-4" v-if="aiAnalytics.user_performance.length > 0">
                    <h6 class="mb-3">
                      <i class="fas fa-users text-info me-2"></i>
                      User Performance Analysis
                    </h6>
                    <div class="table-responsive">
                      <table class="table table-sm">
                        <thead>
                          <tr>
                            <th>User</th>
                            <th>Role</th>
                            <th>Tasks</th>
                            <th>Completed</th>
                            <th>Completion Rate</th>
                            <th>Performance Score</th>
                            <th>Status</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="user in aiAnalytics.user_performance" :key="user.user.id">
                            <td>
                              <strong>{{ user.user.name }}</strong>
                            </td>
                            <td>
                              <span class="badge bg-secondary">{{ user.user.role }}</span>
                            </td>
                            <td>{{ user.total_assigned }}</td>
                            <td>{{ user.completed }}</td>
                            <td>
                              <div class="progress" style="height: 20px;">
                                <div 
                                  class="progress-bar" 
                                  :class="getProgressClass(user.completion_rate)"
                                  :style="{ width: user.completion_rate + '%' }"
                                >
                                  {{ user.completion_rate }}%
                                </div>
                              </div>
                            </td>
                            <td>
                              <span class="badge" :class="getPerformanceClass(user.performance_score)">
                                {{ user.performance_score }}
                              </span>
                            </td>
                            <td>
                              <span class="badge" :class="getPerformanceStatusClass(user.performance_score)">
                                {{ getPerformanceStatus(user.performance_score) }}
                              </span>
                            </td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <!-- Priority Analysis -->
                  <div class="mb-4" v-if="aiAnalytics.priority_analysis">
                    <h6 class="mb-4">
                      <i class="fas fa-exclamation-triangle text-warning me-2"></i>
                      Priority Analysis
                    </h6>
                    <div class="row">
                      <div class="col-md-4">
                        <div class="card border-danger">
                          <div class="card-body text-center">
                            <div class="h4 text-danger mb-1">{{ aiAnalytics.priority_analysis.high_priority_delayed }}</div>
                            <small class="text-muted">High Priority Delayed</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-4">
                        <div class="card border-warning">
                          <div class="card-body text-center">
                            <div class="h4 text-warning mb-1">{{ aiAnalytics.priority_analysis.medium_priority_delayed }}</div>
                            <small class="text-muted">Medium Priority Delayed</small>
                          </div>
                        </div>
                      </div>
                      <div class="col-md-4">
                        <div class="card border-info">
                          <div class="card-body text-center">
                            <div class="h4 text-info mb-1">{{ aiAnalytics.priority_analysis.tasks_needing_attention }}</div>
                            <small class="text-muted">Need Attention</small>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- AI Insights -->
                  <div class="mb-4" v-if="aiAnalytics.ai_insights">
                    <h6 class="mb-3">
                      <i class="fas fa-brain text-primary me-2"></i>
                      AI-Generated Insights
                    </h6>
                    <div class="alert alert-info">
                      <i class="fas fa-lightbulb me-2"></i>
                      {{ aiAnalytics.ai_insights }}
                    </div>
                  </div>

                  <!-- Generated At -->
                  <div class="text-center text-muted">
                    <small>
                      <i class="fas fa-clock me-1"></i>
                      AI analysis generated at: {{ formatAIDate(aiAnalytics.generated_at) }}
                      <br>
                                             <i class="fas fa-robot me-1"></i>
                                               Powered by {{ aiAnalytics.ai_technology || 'LangGraph Workflow' }}
                    </small>
                  </div>
                </div>

                <!-- No AI Data -->
                <div v-else class="text-center text-muted py-4">
                  <i class="fas fa-robot fa-3x mb-3"></i>
                  <p>No AI analytics available yet.</p>
                  <p class="small">Click "Refresh AI Analysis" to generate intelligent insights.</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Recent Activity -->
        <div class="row">
          <div class="col-lg-6">
            <div class="card">
              <div class="card-header">
                <h5 class="mb-0">Recent Task Updates</h5>
              </div>
              <div class="card-body">
                <div v-if="recentUpdates.length > 0" class="list-group list-group-flush">
                  <div 
                    v-for="update in recentUpdates" 
                    :key="update.id" 
                    class="list-group-item d-flex justify-content-between align-items-start"
                  >
                    <div>
                      <h6 class="mb-1">{{ update.task_title }}</h6>
                      <small class="text-muted">
                        {{ update.description }} - {{ update.user_name }}
                      </small>
                    </div>
                    <small class="text-muted">{{ formatDate(update.created_at) }}</small>
                  </div>
                </div>
                <div v-else class="text-center text-muted">
                  <i class="fas fa-history fa-2x mb-2"></i>
                  <p>No recent updates</p>
                </div>
              </div>
            </div>
          </div>
          <div class="col-lg-6">
            <div class="card">
              <div class="card-header">
                <h5 class="mb-0">Upcoming Deadlines</h5>
              </div>
              <div class="card-body">
                <div v-if="upcomingDeadlines.length > 0" class="list-group list-group-flush">
                  <div 
                    v-for="task in upcomingDeadlines" 
                    :key="task.id" 
                    class="list-group-item d-flex justify-content-between align-items-start"
                  >
                    <div>
                      <h6 class="mb-1">{{ task.title }}</h6>
                      <small class="text-muted">
                        Assigned to {{ task.assigned_to_name }}
                      </small>
                    </div>
                    <div class="text-end">
                      <span :class="getPriorityBadgeClass(task.priority)">
                        {{ getPriorityLabel(task.priority) }}
                      </span>
                      <br>
                      <small class="text-muted">{{ formatDate(task.due_date) }}</small>
                    </div>
                  </div>
                </div>
                <div v-else class="text-center text-muted">
                  <i class="fas fa-calendar fa-2x mb-2"></i>
                  <p>No upcoming deadlines</p>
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
import { ref, onMounted, computed } from 'vue'
import { useStore } from 'vuex'
import { Chart, registerables } from 'chart.js'
import moment from 'moment'
import api from '@/services/api'

Chart.register(...registerables)

export default {
  name: 'Analytics',
  setup() {
    const store = useStore()
    const statusChart = ref(null)
    const priorityChart = ref(null)
    
    // AI Analytics state
    const aiAnalytics = ref(null)
    const aiLoading = ref(false)
    
    const isLoading = computed(() => store.state.analytics.isLoading)
    const tasks = computed(() => store.state.tasks.tasks || [])
    
    const stats = computed(() => {
      if (!tasks.value.length) return {
        totalTasks: 0,
        completedTasks: 0,
        inProgressTasks: 0,
        pendingTasks: 0,
        overdueTasks: 0,
        onHoldTasks: 0,
        highPriorityTasks: 0,
        thisWeekTasks: 0
      }
      
      const now = moment()
      const thisWeekStart = moment().startOf('week')
      const thisWeekEnd = moment().endOf('week')
      
      return {
        totalTasks: tasks.value.length,
        completedTasks: tasks.value.filter(t => t.status === 'completed').length,
        inProgressTasks: tasks.value.filter(t => t.status === 'in_progress').length,
        pendingTasks: tasks.value.filter(t => t.status === 'pending').length,
        overdueTasks: tasks.value.filter(t => t.due_date && moment(t.due_date).isBefore(now) && t.status !== 'completed').length,
        onHoldTasks: tasks.value.filter(t => t.status === 'on_hold').length,
        highPriorityTasks: tasks.value.filter(t => t.priority === 'high' || t.priority === 'urgent').length,
        thisWeekTasks: tasks.value.filter(t => {
          if (!t.due_date) return false
          const dueDate = moment(t.due_date)
          return dueDate.isBetween(thisWeekStart, thisWeekEnd, 'day', '[]')
        }).length
      }
    })
    
    const completionRate = computed(() => {
      if (stats.value.totalTasks === 0) return 0
      return Math.round((stats.value.completedTasks / stats.value.totalTasks) * 100)
    })
    
    const recentUpdates = computed(() => {
      // This would come from your backend API for task updates/history
      // For now, returning empty array
      return []
    })
    
    const upcomingDeadlines = computed(() => {
      if (!tasks.value.length) return []
      
      return tasks.value
        .filter(t => t.due_date && t.status !== 'completed')
        .sort((a, b) => moment(a.due_date).diff(moment(b.due_date)))
        .slice(0, 5)
        .map(task => ({
          ...task,
          assigned_to_name: task.assigned_to ? 
            `${task.assigned_to.first_name} ${task.assigned_to.last_name}` : 
            'Unassigned'
        }))
    })
    
    const createStatusChart = () => {
      if (!statusChart.value) return
      
      const ctx = statusChart.value.getContext('2d')
      const statusData = {
        'Completed': stats.value.completedTasks,
        'In Progress': stats.value.inProgressTasks,
        'Pending': stats.value.pendingTasks,
        'On Hold': stats.value.onHoldTasks,
        'Overdue': stats.value.overdueTasks
      }
      
      new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: Object.keys(statusData),
          datasets: [{
            data: Object.values(statusData),
            backgroundColor: [
              '#28a745', // Completed - Green
              '#17a2b8', // In Progress - Blue
              '#ffc107', // Pending - Yellow
              '#6c757d', // On Hold - Gray
              '#dc3545'  // Overdue - Red
            ],
            borderWidth: 2,
            borderColor: '#fff'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom'
            }
          }
        }
      })
    }
    
    const createPriorityChart = () => {
      if (!priorityChart.value) return
      
      const ctx = priorityChart.value.getContext('2d')
      const priorityData = {
        'Low': tasks.value.filter(t => t.priority === 'low').length,
        'Medium': tasks.value.filter(t => t.priority === 'medium').length,
        'High': tasks.value.filter(t => t.priority === 'high').length,
        'Urgent': tasks.value.filter(t => t.priority === 'urgent').length
      }
      
      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: Object.keys(priorityData),
          datasets: [{
            label: 'Number of Tasks',
            data: Object.values(priorityData),
            backgroundColor: [
              '#28a745', // Low - Green
              '#ffc107', // Medium - Yellow
              '#fd7e14', // High - Orange
              '#dc3545'  // Urgent - Red
            ],
            borderWidth: 1,
            borderColor: '#fff'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              ticks: {
                stepSize: 1
              }
            }
          },
          plugins: {
            legend: {
              display: false
            }
          }
        }
      })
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
    
    // AI Analytics methods
    const refreshAIAnalytics = async () => {
      aiLoading.value = true
      try {
        const response = await api.get('/ai_analytics/')
        aiAnalytics.value = response.data
        console.log('AI Analytics loaded:', response.data)
      } catch (error) {
        console.error('Error loading AI analytics:', error)
      } finally {
        aiLoading.value = false
      }
    }
    
    // Helper methods for AI analytics display
    const getHealthColor = (rate) => {
      if (rate >= 80) return 'text-success'
      if (rate >= 60) return 'text-warning'
      return 'text-danger'
    }
    
    const getRecommendationClass = (type) => {
      const classes = {
        'urgent': 'alert-danger',
        'warning': 'alert-warning',
        'success': 'alert-success',
        'info': 'alert-info'
      }
      return classes[type] || 'alert-info'
    }
    
    const getRecommendationIcon = (type) => {
      const icons = {
        'urgent': 'fas fa-exclamation-triangle',
        'warning': 'fas fa-exclamation-circle',
        'success': 'fas fa-check-circle',
        'info': 'fas fa-info-circle'
      }
      return icons[type] || 'fas fa-info-circle'
    }
    
    const getProgressClass = (rate) => {
      if (rate >= 80) return 'bg-success'
      if (rate >= 60) return 'bg-warning'
      return 'bg-danger'
    }
    
    const getPerformanceClass = (score) => {
      if (score >= 80) return 'bg-success'
      if (score >= 60) return 'bg-warning'
      return 'bg-danger'
    }
    
    const getPerformanceStatusClass = (score) => {
      if (score >= 80) return 'bg-success'
      if (score >= 60) return 'bg-warning'
      return 'bg-danger'
    }
    
    const getPerformanceStatus = (score) => {
      if (score >= 80) return 'Excellent'
      if (score >= 60) return 'Good'
      return 'Needs Improvement'
    }
    
    const formatAIDate = (dateString) => {
      return moment(dateString).format('MMM DD, YYYY HH:mm')
    }
    
    onMounted(async () => {
      try {
        // Fetch tasks if not already loaded
        if (!tasks.value.length) {
          await store.dispatch('tasks/fetchTasks')
        }
        
        // Create charts after data is loaded
        setTimeout(() => {
          createStatusChart()
          createPriorityChart()
        }, 100)
      } catch (error) {
        console.error('Error loading analytics data:', error)
      }
    })
    
    return {
      isLoading,
      stats,
      completionRate,
      recentUpdates,
      upcomingDeadlines,
      statusChart,
      priorityChart,
      getPriorityBadgeClass,
      getPriorityLabel,
      formatDate,
      // AI Analytics
      aiAnalytics,
      aiLoading,
      refreshAIAnalytics,
      getHealthColor,
      getRecommendationClass,
      getRecommendationIcon,
      getProgressClass,
      getPerformanceClass,
      getPerformanceStatusClass,
      getPerformanceStatus,
      formatAIDate
    }
  }
}
</script>

<style scoped>
.analytics {
  min-height: 100vh;
  background-color: #f8f9fa;
}

.border-left-primary {
  border-left: 0.25rem solid #007bff !important;
}

.border-left-success {
  border-left: 0.25rem solid #28a745 !important;
}

.border-left-warning {
  border-left: 0.25rem solid #ffc107 !important;
}

.border-left-info {
  border-left: 0.25rem solid #17a2b8 !important;
}

.border-left-danger {
  border-left: 0.25rem solid #dc3545 !important;
}

.border-left-secondary {
  border-left: 0.25rem solid #6c757d !important;
}

.border-left-dark {
  border-left: 0.25rem solid #343a40 !important;
}

.card {
  border: none;
  box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
  margin-bottom: 1rem;
}

.card-header {
  background-color: #fff;
  border-bottom: 1px solid #dee2e6;
  font-weight: 600;
}

.badge {
  font-size: 0.75em;
}

.list-group-item {
  border: none;
  border-bottom: 1px solid #e3e6f0;
}

/* Access Level Indicator Styles */
.access-level-indicator {
  font-size: 0.85rem;
  padding: 0.25rem 0.5rem;
  border-radius: 0.25rem;
  background-color: #f8f9fa;
}

.access-level-admin {
  color: #28a745;
  font-weight: 600;
}

.access-level-supervisor {
  color: #17a2b8;
  font-weight: 600;
}

.access-level-intern {
  color: #ffc107;
  font-weight: 600;
}

.list-group-item:last-child {
  border-bottom: none;
}

/* AI Analytics Styles */
.alert {
  border-radius: 0.5rem;
  border: none;
}

.alert-danger {
  background-color: #f8d7da;
  color: #721c24;
}

.alert-warning {
  background-color: #fff3cd;
  color: #856404;
}

.alert-success {
  background-color: #d1e7dd;
  color: #0f5132;
}

.alert-info {
  background-color: #d1ecf1;
  color: #0c5460;
}

.progress {
  background-color: #e9ecef;
  border-radius: 0.25rem;
}

.progress-bar {
  border-radius: 0.25rem;
}

.table-sm td, .table-sm th {
  padding: 0.5rem;
  vertical-align: middle;
}

.border-danger {
  border-color: #dc3545 !important;
}

.border-warning {
  border-color: #ffc107 !important;
}

.border-info {
  border-color: #17a2b8 !important;
}
</style> 