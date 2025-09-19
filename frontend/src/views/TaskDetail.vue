<template>
  <div class="task-detail">
    <div class="container mt-4">
      <div class="row">
        <div class="col-12">
          <!-- Loading State -->
          <div v-if="loading" class="text-center py-4">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-2">Loading task details...</p>
          </div>
          
          <!-- Task Details -->
          <div v-else-if="task" class="row">
            <!-- Main Task Info -->
            <div class="col-lg-8">
              <div class="card mb-4">
                <div class="card-header d-flex justify-content-between align-items-center">
                  <h3>{{ task.title }}</h3>
                  <div class="btn-group">
                    <button 
                      class="btn btn-warning btn-sm" 
                      @click="editTask"
                      v-if="canEditTask"
                    >
                      <i class="fas fa-edit"></i> Edit
                    </button>
                    <button 
                      class="btn btn-danger btn-sm" 
                      @click="deleteTask"
                      v-if="canDeleteTask"
                    >
                      <i class="fas fa-trash"></i> Delete
                    </button>
                  </div>
                </div>
                <div class="card-body">
                  <div class="row mb-4">
                    <div class="col-md-6">
                      <h6 class="text-muted">Description</h6>
                      <p>{{ task.description }}</p>
                    </div>
                    <div class="col-md-6">
                      <h6 class="text-muted">Notes</h6>
                      <p v-if="task.notes">{{ task.notes }}</p>
                      <p v-else class="text-muted">No notes</p>
                    </div>
                  </div>
                  
                  <div class="row mb-4">
                    <div class="col-md-6">
                      <h6 class="text-muted">Assigned To</h6>
                      <p v-if="task.assigned_to">
                        {{ task.assigned_to.first_name }} {{ task.assigned_to.last_name }}
                        <span class="badge bg-secondary ms-2">{{ task.assigned_to.role }}</span>
                      </p>
                    </div>
                    <div class="col-md-6">
                      <h6 class="text-muted">Assigned By</h6>
                      <p v-if="task.assigned_by">
                        {{ task.assigned_by.first_name }} {{ task.assigned_by.last_name }}
                      </p>
                    </div>
                  </div>
                  
                  <div class="row mb-4">
                    <div class="col-md-4">
                      <h6 class="text-muted">Status</h6>
                      <span :class="getStatusClass(task.status)">
                        {{ getStatusLabel(task.status) }}
                      </span>
                    </div>
                    <div class="col-md-4">
                      <h6 class="text-muted">Priority</h6>
                      <span :class="getPriorityClass(task.priority)">
                        {{ getPriorityLabel(task.priority) }}
                      </span>
                    </div>
                    <div class="col-md-4">
                      <h6 class="text-muted">Due Date</h6>
                      <p :class="{ 'text-danger': task.is_overdue }">
                        {{ formatDate(task.due_date) }}
                        <span v-if="task.is_overdue" class="badge bg-danger ms-2">Overdue</span>
                      </p>
                    </div>
                  </div>
                  
                  <!-- Progress Tracking -->
                  <div class="mb-4">
                    <h6 class="text-muted">Progress</h6>
                    <div class="progress mb-2" style="height: 25px;">
                      <div 
                        class="progress-bar" 
                        :class="getProgressClass(currentProgress)"
                        :style="{ width: currentProgress + '%' }"
                      >
                        {{ currentProgress }}%
                      </div>
                    </div>
                    <div class="row">
                      <div class="col-md-6">
                        <small class="text-muted">Estimated: {{ task.estimated_hours || 'Not set' }} hours</small>
                      </div>
                      <div class="col-md-6">
                        <small class="text-muted">Actual: {{ task.actual_hours || 'Not set' }} hours</small>
                      </div>
                    </div>
                  </div>
                  
                  <!-- Progress Update (for assigned user or admin) -->
                  <div v-if="canUpdateProgress" class="mb-4">
                    <h6 class="text-muted">Update Progress</h6>
                                         <div class="row">
                       <div class="col-md-6">
                         <input 
                           type="range" 
                           class="form-range" 
                           v-model="progressUpdate" 
                           min="0" 
                           max="100"
                           @input="updateProgress"
                         />
                         <div class="mt-2">
                           <small class="text-muted">Current: {{ currentProgress }}% → New: {{ currentProgressUpdate }}%</small>
                         </div>
                       </div>
                       <div class="col-md-6">
                         <span class="badge bg-primary">{{ currentProgressUpdate }}%</span>
                         <button 
                           class="btn btn-primary btn-sm ms-2" 
                           @click="handleSaveProgress"
                           :disabled="savingProgress"
                         >
                           <span v-if="savingProgress" class="spinner-border spinner-border-sm me-1"></span>
                           Save Progress
                         </button>
                       </div>
                     </div>
                    <div class="mt-2">
                      <textarea 
                        class="form-control form-control-sm" 
                        v-model="progressNotes" 
                        placeholder="Add notes about this progress update..."
                        rows="2"
                      ></textarea>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- Process Steps Section -->
              <div class="card mb-4">
                <div class="card-header d-flex justify-content-between align-items-center">
                  <h5>Process Steps</h5>
                  <div class="btn-group">
                    <button 
                      class="btn btn-outline-secondary btn-sm" 
                      @click="openReorderModal"
                      v-if="canManageSteps && processSteps.length > 1"
                      title="Reorder Steps"
                    >
                      <i class="fas fa-sort"></i> Reorder
                    </button>
                                         <button 
                       class="btn btn-primary btn-sm" 
                       @click="openAddStepModal"
                       v-if="canManageSteps"
                     >
                       <i class="fas fa-plus"></i> Add Step
                     </button>
                  </div>
                </div>
                <div class="card-body">
                  <!-- Process Steps List -->
                  <div v-if="processSteps.length > 0" class="process-steps">
                    <div 
                      v-for="(step, index) in processSteps" 
                      :key="step.id" 
                      class="step-item border rounded p-3 mb-3"
                      :class="{ 'step-completed': step.is_completed }"
                    >
                      <div class="d-flex justify-content-between align-items-start">
                        <div class="flex-grow-1">
                          <div class="d-flex align-items-center mb-2">
                            <span class="step-number me-2">{{ step.order }}</span>
                            <h6 class="mb-0">{{ step.title }}</h6>
                            <span 
                              v-if="step.is_completed" 
                              class="badge bg-success ms-2"
                            >
                              Completed
                            </span>
                          </div>
                          <p v-if="step.description" class="text-muted mb-2">{{ step.description }}</p>
                          <div class="row">
                            <div class="col-md-4">
                              <small class="text-muted">Estimated: {{ step.estimated_hours || 'Not set' }}h</small>
                            </div>
                            <div class="col-md-4">
                              <small class="text-muted">Actual: {{ step.actual_hours || 'Not set' }}h</small>
                            </div>
                            <div class="col-md-4">
                              <small class="text-muted">Completed: {{ step.completed_at ? formatDate(step.completed_at) : 'Not completed' }}</small>
                            </div>
                          </div>
                          <p v-if="step.notes" class="text-muted mt-2 mb-0"><strong>Notes:</strong> {{ step.notes }}</p>
                        </div>
                        <div class="btn-group ms-2">
                          <button 
                            v-if="!step.is_completed && canManageSteps"
                            class="btn btn-success btn-sm" 
                            @click="completeStep(step)"
                          >
                            <i class="fas fa-check"></i>
                          </button>
                          <button 
                            v-if="canManageSteps"
                            class="btn btn-warning btn-sm" 
                            @click="editStep(step)"
                          >
                            <i class="fas fa-edit"></i>
                          </button>
                          <button 
                            v-if="canManageSteps"
                            class="btn btn-danger btn-sm" 
                            @click="deleteStep(step)"
                          >
                            <i class="fas fa-trash"></i>
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div v-else class="text-center text-muted">
                    <i class="fas fa-list-ol fa-2x mb-2"></i>
                    <p>No process steps defined yet</p>
                    <p class="small">Add steps to break down this task into manageable parts</p>
                  </div>
                </div>
              </div>
              
              <!-- Progress History Section -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5>Progress History</h5>
                </div>
                <div class="card-body">
                  <div v-if="progressHistory.length > 0" class="progress-timeline">
                    <div 
                      v-for="(entry, index) in progressHistory" 
                      :key="entry.id" 
                      class="timeline-item border-start border-2 ps-3 pb-3"
                      :class="getTimelineBorderClass(entry)"
                    >
                      <div class="d-flex justify-content-between align-items-start mb-2">
                        <div>
                          <strong>{{ entry.user.first_name }} {{ entry.user.last_name }}</strong>
                          <small class="text-muted ms-2">{{ formatDate(entry.created_at) }}</small>
                        </div>
                        <span class="badge" :class="getProgressChangeClass(entry)">
                          {{ entry.old_progress }}% → {{ entry.new_progress }}%
                        </span>
                      </div>
                      <p v-if="entry.notes" class="text-muted mb-0">{{ entry.notes }}</p>
                                             <div v-else class="text-muted small">
                         Progress updated from {{ entry.old_progress }}% to {{ entry.new_progress }}%
                         <span v-if="entry.notes && entry.notes !== `Progress updated from ${entry.old_progress}% to ${entry.new_progress}%`" class="ms-2">
                           ({{ entry.notes }})
                         </span>
                       </div>
                    </div>
                  </div>
                  <div v-else class="text-center text-muted">
                    <i class="fas fa-history fa-2x mb-2"></i>
                    <p>No progress updates yet</p>
                    <p class="small">Progress updates will appear here with timestamps and notes</p>
                  </div>
                </div>
              </div>
              
              <!-- Comments Section -->
              <div class="card">
                <div class="card-header">
                  <h5>Comments</h5>
                </div>
                <div class="card-body">
                  <!-- Add Comment -->
                  <div class="mb-3">
                    <textarea 
                      class="form-control" 
                      v-model="newComment" 
                      placeholder="Add a comment..."
                      rows="3"
                    ></textarea>
                    <button 
                      class="btn btn-primary mt-2" 
                      @click="addComment"
                      :disabled="!newComment.trim() || savingComment"
                    >
                      <span v-if="savingComment" class="spinner-border spinner-border-sm me-1"></span>
                      Add Comment
                    </button>
                  </div>
                  
                  <!-- Comments List -->
                  <div v-if="comments.length > 0">
                    <div 
                      v-for="comment in comments" 
                      :key="comment.id" 
                      class="comment-item border-bottom pb-3 mb-3"
                    >
                      <div class="d-flex justify-content-between">
                        <div>
                          <strong>{{ comment.author.first_name }} {{ comment.author.last_name }}</strong>
                          <small class="text-muted ms-2">{{ formatDate(comment.created_at) }}</small>
                        </div>
                        <button 
                          v-if="canDeleteComment(comment)"
                          class="btn btn-sm btn-outline-danger"
                          @click="deleteComment(comment.id)"
                        >
                          <i class="fas fa-trash"></i>
                        </button>
                      </div>
                      <p class="mt-2 mb-0">{{ comment.content }}</p>
                    </div>
                  </div>
                  <div v-else class="text-center text-muted">
                    <i class="fas fa-comments fa-2x mb-2"></i>
                    <p>No comments yet</p>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- Sidebar -->
            <div class="col-lg-4">
              <div class="card mb-4">
                <div class="card-header">
                  <h5>Task Information</h5>
                </div>
                <div class="card-body">
                  <div class="mb-3">
                    <h6 class="text-muted">Created</h6>
                    <p>{{ formatDate(task.created_at) }}</p>
                  </div>
                  <div class="mb-3">
                    <h6 class="text-muted">Assigned Date</h6>
                    <p>{{ formatDate(task.assigned_date) }}</p>
                  </div>
                  <div class="mb-3" v-if="task.completed_date">
                    <h6 class="text-muted">Completed Date</h6>
                    <p>{{ formatDate(task.completed_date) }}</p>
                  </div>
                  <div class="mb-3">
                    <h6 class="text-muted">Days Remaining</h6>
                    <p :class="daysRemainingClass">
                      {{ daysRemainingText }}
                    </p>
                  </div>
                </div>
              </div>
              
              <!-- Progress History -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5>Progress History</h5>
                </div>
                <div class="card-body">
                  <div v-if="progressHistory.length > 0" class="progress-timeline">
                    <div 
                      v-for="entry in progressHistory" 
                      :key="entry.id" 
                      class="timeline-item border-start border-primary ps-3 pb-3"
                    >
                      <div class="d-flex justify-content-between">
                        <div>
                          <strong>{{ entry.old_progress }}% → {{ entry.new_progress }}%</strong>
                          <br>
                          <small class="text-muted">{{ entry.user.first_name }} {{ entry.user.last_name }}</small>
                        </div>
                        <small class="text-muted">{{ formatDate(entry.created_at) }}</small>
                      </div>
                      <p v-if="entry.notes" class="text-muted mt-1 mb-0 small">{{ entry.notes }}</p>
                    </div>
                  </div>
                  <div v-else class="text-center text-muted">
                    <i class="fas fa-history fa-2x mb-2"></i>
                    <p>No progress updates yet</p>
                  </div>
                </div>
              </div>
              
              <!-- Quick Actions -->
              <div class="card">
                <div class="card-header">
                  <h5>Quick Actions</h5>
                </div>
                <div class="card-body">
                  <div class="d-grid gap-2">
                    <button 
                      class="btn btn-outline-primary" 
                      @click="markAsCompleted"
                      v-if="canCompleteTask"
                    >
                      <i class="fas fa-check"></i> Mark as Completed
                    </button>
                    <button 
                      class="btn btn-outline-warning" 
                      @click="markInProgress"
                      v-if="canStartTask"
                    >
                      <i class="fas fa-play"></i> Start Task
                    </button>
                    <button 
                      class="btn btn-outline-secondary" 
                      @click="markOnHold"
                      v-if="canHoldTask"
                    >
                      <i class="fas fa-pause"></i> Put On Hold
                    </button>
                    
                    <!-- Debug info - shows when no buttons are visible -->
                    <div v-if="!canCompleteTask && !canStartTask && !canHoldTask" class="text-center text-muted p-3">
                      <p class="mb-2">No actions available</p>
                      <small>
                        Debug: canCompleteTask={{ canCompleteTask }}, 
                        canStartTask={{ canStartTask }}, 
                        canHoldTask={{ canHoldTask }}
                      </small>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Error State -->
          <div v-else class="text-center py-4">
            <i class="fas fa-exclamation-triangle fa-3x text-muted mb-3"></i>
            <h5 class="text-muted">Task not found</h5>
            <p class="text-muted">The task you're looking for doesn't exist or you don't have permission to view it.</p>
            <button class="btn btn-primary" @click="$router.push('/tasks')">
              Back to Tasks
            </button>
          </div>
        </div>
      </div>
    </div>
    
         <!-- Add/Edit Step Modal -->
     <div class="modal fade" :class="{ show: showAddStepModal }" :style="{ display: showAddStepModal ? 'block' : 'none' }" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editingStep ? 'Edit Step' : 'Add New Step' }}</h5>
            <button type="button" class="btn-close" @click="closeStepModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="saveStep">
              <div class="mb-3">
                <label class="form-label">Step Title *</label>
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="stepForm.title" 
                  required
                />
              </div>
              <div class="mb-3">
                <label class="form-label">Description</label>
                <textarea 
                  class="form-control" 
                  v-model="stepForm.description" 
                  rows="3"
                ></textarea>
              </div>
              <div class="row">
                <div class="col-md-6">
                  <div class="mb-3">
                    <label class="form-label">Order</label>
                    <input 
                      type="number" 
                      class="form-control" 
                      v-model="stepForm.order" 
                      min="1"
                    />
                  </div>
                </div>
                <div class="col-md-6">
                  <div class="mb-3">
                    <label class="form-label">Estimated Hours</label>
                    <input 
                      type="number" 
                      class="form-control" 
                      v-model="stepForm.estimated_hours" 
                      step="0.5"
                      min="0"
                    />
                  </div>
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label">Notes</label>
                <textarea 
                  class="form-control" 
                  v-model="stepForm.notes" 
                  rows="2"
                ></textarea>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeStepModal">Cancel</button>
            <button type="button" class="btn btn-primary" @click="saveStep" :disabled="savingStep">
              <span v-if="savingStep" class="spinner-border spinner-border-sm me-1"></span>
              {{ editingStep ? 'Update' : 'Add' }} Step
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Complete Step Modal -->
    <div class="modal fade" :class="{ show: showCompleteStepModal }" :style="{ display: showCompleteStepModal ? 'block' : 'none' }" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Complete Step: {{ completingStep?.title }}</h5>
            <button type="button" class="btn-close" @click="closeCompleteStepModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="confirmCompleteStep">
              <div class="mb-3">
                <label class="form-label">Actual Hours Spent</label>
                <input 
                  type="number" 
                  class="form-control" 
                  v-model="completeStepForm.actual_hours" 
                  step="0.5"
                  min="0"
                />
              </div>
              <div class="mb-3">
                <label class="form-label">Completion Notes</label>
                <textarea 
                  class="form-control" 
                  v-model="completeStepForm.notes" 
                  rows="3"
                  placeholder="Describe what was accomplished..."
                ></textarea>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeCompleteStepModal">Cancel</button>
            <button type="button" class="btn btn-success" @click="confirmCompleteStep" :disabled="completingStep">
              <span v-if="completingStep" class="spinner-border spinner-border-sm me-1"></span>
              Complete Step
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Reorder Steps Modal -->
    <div class="modal fade" :class="{ show: showReorderModal }" :style="{ display: showReorderModal ? 'block' : 'none' }" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Reorder Process Steps</h5>
            <button type="button" class="btn-close" @click="closeReorderModal"></button>
          </div>
          <div class="modal-body">
            <p class="text-muted mb-3">Drag and drop steps to reorder them, or use the number inputs to set specific orders.</p>
            <div class="reorder-steps">
              <div 
                v-for="(step, index) in reorderSteps" 
                :key="step.id" 
                class="reorder-step-item border rounded p-3 mb-2 d-flex align-items-center"
              >
                <div class="me-3">
                  <i class="fas fa-grip-vertical text-muted"></i>
                </div>
                <div class="flex-grow-1">
                  <h6 class="mb-1">{{ step.title }}</h6>
                  <small class="text-muted">{{ step.description || 'No description' }}</small>
                </div>
                <div class="ms-3">
                  <input 
                    type="number" 
                    class="form-control form-control-sm" 
                    v-model="step.order" 
                    min="1"
                    style="width: 80px;"
                  />
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeReorderModal">Cancel</button>
            <button type="button" class="btn btn-primary" @click="saveStepOrder" :disabled="savingOrder">
              <span v-if="savingOrder" class="spinner-border spinner-border-sm me-1"></span>
              Save Order
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Modal Backdrop -->
    <div v-if="showAddStepModal || showCompleteStepModal || showReorderModal" class="modal-backdrop fade show"></div>
  </div>
</template>

<script>
import { mapState, mapActions } from 'vuex'
import moment from 'moment'
import api from '@/services/api'

export default {
  name: 'TaskDetail',
  data() {
    return {
      task: null,
      comments: [],
      processSteps: [],
      progressHistory: [],
      newComment: '',
      progressUpdate: 0,
      progressNotes: '',
      loading: true,
      savingProgress: false,
      savingComment: false,
      savingStep: false,
      savingOrder: false,
      completingStep: false,
      showAddStepModal: false,
      showCompleteStepModal: false,
      showReorderModal: false,
      editingStep: null,
      completingStep: null,
      reorderSteps: [],
      stepForm: {
        title: '',
        description: '',
        order: 1,
        estimated_hours: null,
        notes: ''
      },
      completeStepForm: {
        actual_hours: null,
        notes: ''
      }
    }
  },
  computed: {
    ...mapState('auth', ['user']),
    
    canEditTask() {
      return this.user && (
        this.user.is_admin || 
        this.user.is_supervisor || 
        this.task?.assigned_by?.id === this.user.id ||
        this.task?.assigned_to?.id === this.user.id
      )
    },
    
    canDeleteTask() {
      return this.user && (
        this.user.is_admin || 
        this.user.is_supervisor || 
        this.task?.assigned_by === this.user.id
      )
    },
    
    canUpdateProgress() {
      return this.user && (
        this.user.is_admin || 
        this.user.is_supervisor || 
        this.task?.assigned_to?.id === this.user.id
      )
    },
    
         canManageSteps() {
       const canManage = this.user && (
         this.user.is_admin || 
         this.user.is_supervisor || 
         this.task?.assigned_to?.id === this.user.id ||
         this.task?.assigned_by?.id === this.user.id
       )
       
       console.log('canManageSteps check:', {
         user: this.user,
         userIsAdmin: this.user?.is_admin,
         userIsSupervisor: this.user?.is_supervisor,
         taskAssignedTo: this.task?.assigned_to?.id,
         currentUserId: this.user?.id,
         taskAssignedBy: this.task?.assigned_by?.id,
         result: canManage
       })
       
       return canManage
     },
    
    canCompleteTask() {
      const canComplete = this.task && this.task.status !== 'completed' && (
        this.user?.is_admin || 
        this.user?.is_supervisor || 
        this.task?.assigned_to?.id === this.user?.id ||
        this.task?.assigned_by?.id === this.user?.id
      )
      
      console.log('canCompleteTask check:', {
        task: this.task?.id,
        taskStatus: this.task?.status,
        user: this.user?.id,
        userIsAdmin: this.user?.is_admin,
        userIsSupervisor: this.user?.is_supervisor,
        taskAssignedTo: this.task?.assigned_to?.id,
        taskAssignedBy: this.task?.assigned_by?.id,
        result: canComplete
      })
      
      return canComplete
    },
    
    canStartTask() {
      return this.task && this.task.status === 'pending' && (
        this.user?.is_admin || 
        this.user?.is_supervisor || 
        this.task?.assigned_to?.id === this.user?.id ||
        this.task?.assigned_by?.id === this.user?.id
      )
    },
    
    canHoldTask() {
      return this.task && this.task.status === 'in_progress' && (
        this.user?.is_admin || 
        this.user?.is_supervisor || 
        this.task?.assigned_to?.id === this.user?.id ||
        this.task?.assigned_by?.id === this.user?.id
      )
    },
    
    // Computed property to ensure progress is always a number
    currentProgress() {
      return this.task?.progress_percentage || 0
    },
    
    // Computed property to ensure progress update is always a number
    currentProgressUpdate() {
      return this.progressUpdate || 0
    },
    
    // Computed property for days remaining
    daysRemaining() {
      if (!this.task || !this.task.due_date) return null
      
      const today = new Date()
      const dueDate = new Date(this.task.due_date)
      const diffTime = dueDate - today
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
      
      return diffDays
    },
    
    // Computed property for days remaining text
    daysRemainingText() {
      if (this.daysRemaining === null) return 'No due date set'
      if (this.daysRemaining < 0) return `${Math.abs(this.daysRemaining)} days overdue`
      if (this.daysRemaining === 0) return 'Due today'
      if (this.daysRemaining === 1) return '1 day remaining'
      return `${this.daysRemaining} days remaining`
    },
    
    // Computed property for days remaining color class
    daysRemainingClass() {
      if (this.daysRemaining === null) return 'text-muted'
      if (this.daysRemaining < 0) return 'text-danger'
      if (this.daysRemaining <= 3) return 'text-warning'
      return 'text-success'
    }
  },
  methods: {
    ...mapActions('tasks', ['fetchTask', 'updateTask', 'deleteTaskAction', 'addCommentAction', 'deleteCommentAction', 'updateProgressAction']),
    
         async loadTask() {
       try {
         const taskId = this.$route.params.id
         this.task = await this.fetchTask(taskId)
         
         console.log('Task loaded:', this.task)
         console.log('Task progress:', this.task.progress_percentage)
         console.log('Current user:', this.user)
         console.log('User permissions:', {
           isAdmin: this.user?.is_admin,
           isSupervisor: this.user?.is_supervisor,
           userId: this.user?.id
         })
         
         // Initialize progress update with current task progress or 0
         this.progressUpdate = this.task.progress_percentage || 0
         console.log('Progress update initialized to:', this.progressUpdate)
         
         await Promise.all([
           this.loadComments(),
           this.loadProcessSteps(),
           this.loadProgressHistory()
         ])
       } catch (error) {
         console.error('Error loading task:', error)
         
         // Better error handling
         let errorMessage = 'Failed to load task'
         if (error.response?.data?.detail) {
           errorMessage = error.response.data.detail
         } else if (error.response?.data?.message) {
           errorMessage = error.response.data.message
         } else if (error.message) {
           errorMessage = error.message
         }
         
         if (this.$toast) {
           this.$toast.error(errorMessage)
         } else {
           console.error(errorMessage)
         }
       } finally {
         this.loading = false
       }
     },
    
    async loadComments() {
      try {
        const taskId = this.$route.params.id
        const response = await api.get(`/tasks/${taskId}/comments/`)
        this.comments = response.data
      } catch (error) {
        console.error('Error loading comments:', error)
      }
    },
    
         async loadProcessSteps() {
       try {
         const taskId = this.$route.params.id
         console.log('Loading process steps for task:', taskId)
         const response = await api.get(`/tasks/${taskId}/process_steps/`)
         console.log('Process steps response:', response.data)
         this.processSteps = response.data
       } catch (error) {
         console.error('Error loading process steps:', error)
         console.error('Error details:', {
           message: error.message,
           response: error.response,
           status: error.response?.status,
           data: error.response?.data
         })
       }
     },
    
    async loadProgressHistory() {
      try {
        const taskId = this.$route.params.id
        const response = await api.get(`/tasks/${taskId}/progress_history/`)
        console.log('Progress history response:', response.data)
        this.progressHistory = response.data
      } catch (error) {
        console.error('Error loading progress history:', error)
      }
    },
    
    async updateProgress() {
      console.log('updateProgress called with:', this.progressUpdate)
      // Real-time progress update preview
    },
    
    handleSaveProgress() {
      console.log('handleSaveProgress clicked!')
      console.log('Current task:', this.task)
      console.log('Current progressUpdate:', this.progressUpdate)
      console.log('Current progressNotes:', this.progressNotes)
      console.log('API available:', !!api)
      
      if (!this.task || !this.task.id) {
        console.error('No task loaded or task ID missing')
        if (this.$toast) {
          this.$toast.error('No task loaded')
        }
        return
      }
      
      if (this.progressUpdate === null || this.progressUpdate === undefined) {
        console.error('Progress update value is invalid:', this.progressUpdate)
        if (this.$toast) {
          this.$toast.error('Invalid progress value')
        }
        return
      }
      
      if (!api) {
        console.error('API service not available')
        if (this.$toast) {
          this.$toast.error('API service not available')
        }
        return
      }
      
      this.saveProgress()
    },
    
    async saveProgress() {
      console.log('saveProgress called with:', {
        taskId: this.task?.id,
        progressUpdate: this.progressUpdate,
        progressNotes: this.progressNotes
      })
      
      this.savingProgress = true
      try {
        // Store the old progress value for comparison
        const oldProgress = this.task.progress_percentage || 0
        
        const response = await api.post(`/tasks/${this.task.id}/update_progress/`, {
          progress_percentage: this.progressUpdate,  // Changed from 'progress' to 'progress_percentage'
          notes: this.progressNotes
        })
        
        console.log('Progress update response:', response)
        
        // Update local task data with the new progress
        this.task.progress_percentage = this.progressUpdate
        
        // Clear the notes
        this.progressNotes = ''
        
        // Refresh progress history to show the new entry
        await this.loadProgressHistory()
        
        // Show success message with progress change
        const message = `Progress updated from ${oldProgress}% to ${this.progressUpdate}%`
        if (this.$toast) {
          this.$toast.success(message)
        } else {
          console.log(message)
        }
        
        console.log('Progress updated successfully:', {
          oldProgress,
          newProgress: this.progressUpdate,
          taskProgress: this.task.progress_percentage
        })
        
      } catch (error) {
        console.error('Error updating progress:', error)
        console.error('Error details:', {
          message: error.message,
          response: error.response,
          status: error.response?.status,
          data: error.response?.data
        })
        
        // Better error handling
        let errorMessage = 'Failed to update progress'
        if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message
        } else if (error.message) {
          errorMessage = error.message
        }
        
        if (this.$toast) {
          this.$toast.error(errorMessage)
        } else {
          console.error(errorMessage)
        }
      } finally {
        this.savingProgress = false
      }
    },
    
    async addComment() {
      if (!this.newComment.trim()) return
      
      this.savingComment = true
      try {
        await this.addCommentAction({
          taskId: this.task.id,
          content: this.newComment
        })
        this.newComment = ''
        await this.loadComments()
        this.$toast.success('Comment added successfully')
      } catch (error) {
        console.error('Error adding comment:', error)
        this.$toast.error('Failed to add comment')
      } finally {
        this.savingComment = false
      }
    },
    
    async deleteComment(commentId) {
      if (!confirm('Are you sure you want to delete this comment?')) return
      
      try {
        await this.deleteCommentAction({ taskId: this.task.id, commentId })
        await this.loadComments()
        this.$toast.success('Comment deleted successfully')
      } catch (error) {
        console.error('Error deleting comment:', error)
        this.$toast.error('Failed to delete comment')
      }
    },
    
    canDeleteComment(comment) {
      return this.user && (
        this.user.is_admin || 
        this.user.is_supervisor || 
        comment.author === this.user.id
      )
    },
    
    async markAsCompleted() {
      try {
        await this.updateTask({ id: this.task.id, data: { status: 'completed', progress_percentage: 100 } })
        
        // Update local task data
        this.task.status = 'completed'
        this.task.progress_percentage = 100
        
        // Show success message
        if (this.$toast) {
          this.$toast.success('Task marked as completed')
        } else {
          console.log('Task marked as completed')
        }
      } catch (error) {
        console.error('Error completing task:', error)
        
        // Better error handling
        let errorMessage = 'Failed to complete task'
        if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message
        } else if (error.message) {
          errorMessage = error.message
        }
        
        if (this.$toast) {
          this.$toast.error(errorMessage)
        } else {
          console.error(errorMessage)
        }
      }
    },
    
    async markInProgress() {
      try {
        await this.updateTask({ id: this.task.id, data: { status: 'in_progress' } })
        
        // Update local task data
        this.task.status = 'in_progress'
        
        // Show success message
        if (this.$toast) {
          this.$toast.success('Task started')
        } else {
          console.log('Task started')
        }
      } catch (error) {
        console.error('Error starting task:', error)
        
        // Better error handling
        let errorMessage = 'Failed to start task'
        if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message
        } else if (error.message) {
          errorMessage = error.message
        }
        
        if (this.$toast) {
          this.$toast.error(errorMessage)
        } else {
          console.error(errorMessage)
        }
      }
    },
    
    async markOnHold() {
      try {
        await this.updateTask({ id: this.task.id, data: { status: 'on_hold' } })
        
        // Update local task data
        this.task.status = 'on_hold'
        
        // Show success message
        if (this.$toast) {
          this.$toast.success('Task put on hold')
        } else {
          console.log('Task put on hold')
        }
      } catch (error) {
        console.error('Error putting task on hold:', error)
        
        // Better error handling
        let errorMessage = 'Failed to put task on hold'
        if (error.response?.data?.detail) {
          errorMessage = error.response.data.detail
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message
        } else if (error.message) {
          errorMessage = error.message
        }
        
        if (this.$toast) {
          this.$toast.error(errorMessage)
        } else {
          console.error(errorMessage)
        }
      }
    },
    
    editTask() {
      this.$router.push(`/tasks/${this.task.id}/edit`)
    },
    
    async deleteTask() {
      if (!confirm(`Are you sure you want to delete "${this.task.title}"?`)) return
      
      try {
        await this.deleteTaskAction(this.task.id)
        this.$toast.success('Task deleted successfully')
        this.$router.push('/tasks')
      } catch (error) {
        console.error('Error deleting task:', error)
        this.$toast.error('Failed to delete task')
      }
    },
    
         // Process Steps Management
     openAddStepModal() {
       console.log('Opening add step modal')
       this.editingStep = null
       
       // Calculate the next available order number
       let nextOrder = 1
       if (this.processSteps.length > 0) {
         const maxOrder = Math.max(...this.processSteps.map(step => step.order || 0))
         nextOrder = maxOrder + 1
       }
       
       this.stepForm = {
         title: '',
         description: '',
         order: nextOrder,
         estimated_hours: null,
         notes: ''
       }
       
       console.log('Step form initialized:', this.stepForm)
       this.showAddStepModal = true
       console.log('Modal state:', this.showAddStepModal)
     },
    
    editStep(step) {
      this.editingStep = step
      this.stepForm = {
        title: step.title,
        description: step.description || '',
        order: step.order,
        estimated_hours: step.estimated_hours,
        notes: step.notes || ''
      }
      this.showAddStepModal = true
    },
    
         async saveStep() {
       console.log('saveStep called with:', this.stepForm)
       this.savingStep = true
       try {
         const stepData = {
           ...this.stepForm,
           task: this.task.id
         }
         
         console.log('Step data to send:', stepData)
         
         if (this.editingStep) {
           console.log('Updating existing step:', this.editingStep.id)
           const response = await api.patch(`/process-steps/${this.editingStep.id}/`, stepData)
           console.log('Step update response:', response)
           if (this.$toast) {
             this.$toast.success('Step updated successfully')
           } else {
             console.log('Step updated successfully')
           }
         } else {
           console.log('Creating new step')
           const response = await api.post('/process-steps/', stepData)
           console.log('Step creation response:', response)
           if (this.$toast) {
             this.$toast.success('Step added successfully')
           } else {
             console.log('Step added successfully')
           }
         }
         
         await this.loadProcessSteps()
         this.closeStepModal()
       } catch (error) {
         console.error('Error saving step:', error)
         console.error('Error details:', {
           message: error.message,
           response: error.response,
           status: error.response?.status,
           data: error.response?.data
         })
         
         let errorMessage = 'Failed to save step'
         if (error.response?.data?.detail) {
           errorMessage = error.response.data.detail
         } else if (error.response?.data?.message) {
           errorMessage = error.response.data.message
         } else if (error.message) {
           errorMessage = error.message
         }
         
         if (this.$toast) {
           this.$toast.error(errorMessage)
         } else {
           console.error(errorMessage)
         }
       } finally {
         this.savingStep = false
       }
     },
    
         async deleteStep(step) {
       if (!confirm(`Are you sure you want to delete step "${step.title}"?`)) return
       
       try {
         console.log('Deleting step:', step.id)
         await api.delete(`/process-steps/${step.id}/`)
         
         // Remove the step from our local array
         this.processSteps = this.processSteps.filter(s => s.id !== step.id)
         
         if (this.$toast) {
           this.$toast.success('Step deleted successfully')
         } else {
           console.log('Step deleted successfully')
         }
       } catch (error) {
         console.error('Error deleting step:', error)
         console.error('Error details:', {
           message: error.message,
           response: error.response,
           status: error.response?.status,
           data: error.response?.data
         })
         
         let errorMessage = 'Failed to delete step'
         if (error.response?.data?.detail) {
           errorMessage = error.response.data.detail
         } else if (error.response?.data?.message) {
           errorMessage = error.response.data.message
         } else if (error.message) {
           errorMessage = error.message
         }
         
         if (this.$toast) {
           this.$toast.error(errorMessage)
         } else {
           console.error(errorMessage)
         }
       }
     },
    
    completeStep(step) {
      this.completingStep = step
      this.completeStepForm = {
        actual_hours: step.estimated_hours,
        notes: ''
      }
      this.showCompleteStepModal = true
    },
    
         async confirmCompleteStep() {
       this.completingStep = true
       try {
         console.log('Completing step:', this.completingStep.id, 'with data:', this.completeStepForm)
         const response = await api.post(`/process-steps/${this.completingStep.id}/complete_step/`, this.completeStepForm)
         
         console.log('Step completion response:', response)
         
         // Update the step in our local array
         const stepIndex = this.processSteps.findIndex(s => s.id === this.completingStep.id)
         if (stepIndex !== -1) {
           this.processSteps[stepIndex] = { ...this.processSteps[stepIndex], ...response.data }
         }
         
         this.closeCompleteStepModal()
         if (this.$toast) {
           this.$toast.success('Step completed successfully')
         } else {
           console.log('Step completed successfully')
         }
       } catch (error) {
         console.error('Error completing step:', error)
         console.error('Error details:', {
           message: error.message,
           response: error.response,
           status: error.response?.status,
           data: error.response?.data
         })
         
         let errorMessage = 'Failed to complete step'
         if (error.response?.data?.detail) {
           errorMessage = error.response.data.detail
         } else if (error.response?.data?.message) {
           errorMessage = error.response.data.message
         } else if (error.message) {
           errorMessage = error.message
         }
         
         if (this.$toast) {
           this.$toast.error(errorMessage)
         } else {
           console.error(errorMessage)
         }
       } finally {
         this.completingStep = false
       }
     },
    
    closeStepModal() {
      this.showAddStepModal = false
      this.editingStep = null
      this.stepForm = {
        title: '',
        description: '',
        order: 1,
        estimated_hours: null,
        notes: ''
      }
    },
    
    closeCompleteStepModal() {
      this.showCompleteStepModal = false
      this.completingStep = null
      this.completeStepForm = {
        actual_hours: null,
        notes: ''
      }
    },
    
    // Step Reordering
    openReorderModal() {
      this.reorderSteps = [...this.processSteps].sort((a, b) => a.order - b.order)
      this.showReorderModal = true
    },
    
    async saveStepOrder() {
      this.savingOrder = true
      try {
        const stepOrders = this.reorderSteps.map(step => ({
          id: step.id,
          order: step.order
        }))
        
        await api.post(`/process-steps/reorder_steps/`, {
          task_id: this.task.id,
          step_orders: stepOrders
        })
        
        await this.loadProcessSteps()
        this.closeReorderModal()
        this.$toast.success('Steps reordered successfully')
      } catch (error) {
        console.error('Error reordering steps:', error)
        this.$toast.error('Failed to reorder steps')
      } finally {
        this.savingOrder = false
      }
    },
    
    closeReorderModal() {
      this.showReorderModal = false
      this.reorderSteps = []
    },
    
    // Progress History Helpers
    getTimelineBorderClass(entry) {
      if (entry.new_progress === 100) return 'border-success'
      if (entry.new_progress > entry.old_progress) return 'border-info'
      if (entry.new_progress < entry.old_progress) return 'border-warning'
      return 'border-secondary'
    },
    
    getProgressChangeClass(entry) {
      if (entry.new_progress === 100) return 'bg-success'
      if (entry.new_progress > entry.old_progress) return 'bg-info'
      if (entry.new_progress < entry.old_progress) return 'bg-warning'
      return 'bg-secondary'
    },
    
    getStatusClass(status) {
      const classes = {
        pending: 'badge bg-warning',
        in_progress: 'badge bg-info',
        completed: 'badge bg-success',
        cancelled: 'badge bg-secondary',
        on_hold: 'badge bg-dark'
      }
      return classes[status] || 'badge bg-secondary'
    },
    
    getStatusLabel(status) {
      const labels = {
        pending: 'Pending',
        in_progress: 'In Progress',
        completed: 'Completed',
        cancelled: 'Cancelled',
        on_hold: 'On Hold'
      }
      return labels[status] || status
    },
    
    getPriorityClass(priority) {
      const classes = {
        low: 'badge bg-success',
        medium: 'badge bg-warning',
        high: 'badge bg-danger',
        urgent: 'badge bg-danger'
      }
      return classes[priority] || 'badge bg-secondary'
    },
    
    getPriorityLabel(priority) {
      const labels = {
        low: 'Low',
        medium: 'Medium',
        high: 'High',
        urgent: 'Urgent'
      }
      return labels[priority] || priority
    },
    
    getProgressClass(progress) {
      if (progress >= 80) return 'bg-success'
      if (progress >= 50) return 'bg-warning'
      return 'bg-info'
    },
    
    formatDate(date) {
      return moment(date).format('MMM DD, YYYY HH:mm')
    }
  },
  async mounted() {
    await this.loadTask()
  }
}
</script>

<style scoped>
.task-detail {
  min-height: 100vh;
}

.comment-item:last-child {
  border-bottom: none !important;
}

.progress {
  background-color: #e9ecef;
}

.form-range {
  height: 6px;
}

.process-steps .step-item {
  background-color: #f8f9fa;
  transition: all 0.3s ease;
}

.process-steps .step-item:hover {
  background-color: #e9ecef;
}

.process-steps .step-item.step-completed {
  background-color: #d1e7dd;
  border-color: #198754;
}

.step-number {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background-color: #007bff;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  font-weight: bold;
}

.progress-timeline .timeline-item:last-child {
  border-left: none !important;
}

.progress-timeline .timeline-item {
  position: relative;
}

.progress-timeline .timeline-item::before {
  content: '';
  position: absolute;
  left: -8px;
  top: 0;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background-color: #fff;
  border: 2px solid #dee2e6;
}

.progress-timeline .timeline-item.border-success::before {
  border-color: #198754;
  background-color: #198754;
}

.progress-timeline .timeline-item.border-info::before {
  border-color: #0dcaf0;
  background-color: #0dcaf0;
}

.progress-timeline .timeline-item.border-warning::before {
  border-color: #ffc107;
  background-color: #ffc107;
}

.reorder-step-item {
  transition: all 0.2s ease;
}

.reorder-step-item:hover {
  background-color: #f8f9fa;
  transform: translateX(2px);
}

.reorder-step-item .fa-grip-vertical {
  cursor: grab;
}

.reorder-step-item .fa-grip-vertical:active {
  cursor: grabbing;
}

.modal.show {
  background-color: rgba(0, 0, 0, 0.5);
}
</style> 