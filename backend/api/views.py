from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta

from users.models import User
from tasks.models import Task, TaskComment, TaskNotification, TaskProcessStep, TaskProgressHistory
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer, LoginSerializer,
    TaskSerializer, TaskCreateSerializer, TaskUpdateSerializer,
    TaskCommentSerializer, TaskNotificationSerializer, TaskProcessStepSerializer,
    TaskProgressHistorySerializer, AnalyticsSerializer
)
from .ai_module import run_ai_analytics


class AuthViewSet(viewsets.ViewSet):
    """Authentication views."""
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login(self, request):
        """User login endpoint."""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        """User registration endpoint."""
        print("=== REGISTRATION DEBUG ===")
        print("Request data:", request.data)
        print("Request user:", request.user)
        
        serializer = UserCreateSerializer(data=request.data)
        print("Serializer created")
        
        if serializer.is_valid():
            print("Serializer is valid")
            user = serializer.save()
            print("User created:", user.username)
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        else:
            print("=== VALIDATION ERRORS ===")
            print("Errors:", serializer.errors)
            print("=== END VALIDATION ERRORS ===")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def logout(self, request):
        """User logout endpoint."""
        try:
            print(f"Logout request data: {request.data}")
            refresh_token = request.data.get("refresh")
            print(f"Refresh token received: {refresh_token[:20] if refresh_token else 'None'}...")
            
            if not refresh_token:
                print("No refresh token provided")
                return Response(
                    {"message": "Refresh token is required"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token = RefreshToken(refresh_token)
            token.blacklist()
            print("Token successfully blacklisted")
            return Response({"message": "Successfully logged out"})
        except Exception as e:
            print(f"Logout error: {e}")
            return Response(
                {"message": f"Error logging out: {str(e)}"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['post'])
    def create_user(self, request):
        """Admin endpoint for creating new users."""
        # Check if user has permission to create users
        if not request.user.is_authenticated:
            return Response(
                {"message": "Authentication required"}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not (request.user.is_superuser or request.user.is_admin):
            return Response(
                {"message": "Insufficient permissions"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": "User created successfully",
                "user": UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserViewSet(viewsets.ModelViewSet):
    """User management views."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filterset_fields = ['role', 'department', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'student_id']
    ordering_fields = ['username', 'first_name', 'last_name', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter users based on permissions."""
        user = self.request.user
        queryset = User.objects.select_related('supervisor').all()
        
        if user.is_superuser:
            return queryset
        elif user.is_admin:
            return queryset.exclude(role=User.Role.ADMIN)
        elif user.is_supervisor:
            return queryset.filter(supervisor=user)
        else:
            return queryset.filter(id=user.id)
    
    def get_serializer_class(self):
        """Use different serializers for different actions."""
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer
    
    def perform_create(self, serializer):
        """Create user with proper password handling."""
        user = serializer.save()
        # Password is already handled in the serializer
        return user
    
    def perform_update(self, serializer):
        """Update user with proper validation."""
        user = serializer.save()
        return user
    
    def perform_destroy(self, instance):
        """Prevent admin users from being deleted by non-superusers."""
        user = self.request.user
        if instance.role == User.Role.ADMIN and not user.is_superuser:
            raise PermissionError("Only superusers can delete admin users")
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """Get current user profile."""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        """Update current user profile."""
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def supervisors(self, request):
        """Get list of available supervisors."""
        supervisors = User.objects.filter(role=User.Role.SUPERVISOR, is_active=True)
        serializer = UserSerializer(supervisors, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get user statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total': queryset.count(),
            'active': queryset.filter(is_active=True).count(),
            'inactive': queryset.filter(is_active=False).count(),
            'by_role': {
                'admin': queryset.filter(role=User.Role.ADMIN).count(),
                'supervisor': queryset.filter(role=User.Role.SUPERVISOR).count(),
                'intern': queryset.filter(role=User.Role.INTERN).count(),
            },
            'by_department': queryset.values('department').annotate(
                count=Count('id')
            ).order_by('-count')
        }
        
        return Response(stats)


class TaskViewSet(viewsets.ModelViewSet):
    """Task management views."""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    filterset_fields = ['status', 'priority', 'assigned_to', 'assigned_by']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'priority']
    ordering = ['-created_at']
    
    def dispatch(self, request, *args, **kwargs):
        """Debug all requests to this viewset."""
        print(f"=== REQUEST RECEIVED ===")
        print(f"Method: {request.method}")
        print(f"Path: {request.path}")
        print(f"User: {request.user}")
        print(f"Authorization header: {request.META.get('HTTP_AUTHORIZATION', 'None')}")
        print(f"========================")
        return super().dispatch(request, *args, **kwargs)
    
    def get_queryset(self):
        """Filter tasks based on user permissions."""
        user = self.request.user
        if user.is_superuser or user.is_admin:
            return Task.objects.all()
        elif user.is_supervisor:
            return Task.objects.filter(assigned_to__supervisor=user)
        else:
            return Task.objects.filter(assigned_to=user)
    
    def get_serializer_class(self):
        """Use different serializers for different actions."""
        if self.action == 'create':
            return TaskCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TaskUpdateSerializer
        return TaskSerializer
    
    def perform_create(self, serializer):
        """Set assigned_by to current user."""
        print("=== TASK CREATION DEBUG ===")
        print("Request method:", self.request.method)
        print("Request path:", self.request.path)
        print("Request user:", self.request.user)
        print("Request user is authenticated:", self.request.user.is_authenticated)
        print("Request data:", self.request.data)
        print("Validated data:", serializer.validated_data)
        
        try:
            task = serializer.save(assigned_by=self.request.user)
            print("Task created successfully:", task.id)
            print("=== END DEBUG ===")
        except Exception as e:
            print("ERROR creating task:", str(e))
            import traceback
            traceback.print_exc()
            print("=== END DEBUG ===")
            raise
    
    def create(self, request, *args, **kwargs):
        """Override create to add debugging."""
        print("=== CREATE METHOD DEBUG ===")
        print("Request data:", request.data)
        
        serializer = self.get_serializer(data=request.data)
        print("Serializer created")
        
        if not serializer.is_valid():
            print("=== VALIDATION ERRORS ===")
            print("Errors:", serializer.errors)
            print("=== END VALIDATION ERRORS ===")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        print("Serializer is valid")
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        """Update task progress."""
        print("=== PROGRESS UPDATE DEBUG ===")
        print("Request data:", request.data)
        print("User:", request.user)
        print("User ID:", getattr(request.user, 'id', 'No ID'))
        print("User is authenticated:", request.user.is_authenticated)
        print("Task ID:", pk)
        
        try:
            # Ensure user is authenticated
            if not request.user.is_authenticated:
                print("User not authenticated")
                return Response(
                    {"error": "Authentication required"},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            task = self.get_object()
            print("Task found:", task.id, task.title)
            print("Task assigned_to:", task.assigned_to.id if task.assigned_to else 'None')
            print("Task assigned_by:", task.assigned_by.id if task.assigned_by else 'None')
            print("Task status:", task.status)
            print("Task progress_percentage:", task.progress_percentage)
            
            progress = request.data.get('progress_percentage', 0)
            notes = request.data.get('notes', '')
            
            # Convert progress to integer if it's a string
            try:
                if isinstance(progress, str):
                    progress = int(progress)
                elif not isinstance(progress, int):
                    progress = int(progress)
            except (ValueError, TypeError):
                print("ERROR: Invalid progress value:", progress)
                return Response(
                    {"error": "Invalid progress value. Must be a number between 0 and 100."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            print("Progress:", progress, "Notes:", notes)
            print("Progress type:", type(progress))
            
            # Validate progress range
            if not (0 <= progress <= 100):
                print("ERROR: Progress out of range:", progress)
                return Response(
                    {"error": "Progress must be between 0 and 100."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Check permissions with detailed logging
            print("About to check permissions...")
            try:
                can_edit = task.can_be_edited_by(request.user)
                print("Permission check completed successfully")
                print("Permission check result:", can_edit)
                print("User == assigned_by:", request.user == task.assigned_by)
                print("User == assigned_to:", request.user == task.assigned_to)
                print("User is_admin:", getattr(request.user, 'is_admin', False))
                print("User is_supervisor:", getattr(request.user, 'is_supervisor', False))
            except Exception as perm_error:
                print("ERROR in permission check:", str(perm_error))
                import traceback
                traceback.print_exc()
                raise
            
            if not can_edit:
                print("Permission denied")
                return Response(
                    {"error": "You don't have permission to update this task"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            print("Permission check passed, proceeding with progress update...")
            print("About to call task.update_progress...")
            try:
                task.update_progress(progress, notes, request.user)
                print("Progress updated successfully")
            except Exception as update_error:
                print("ERROR in progress update:", str(update_error))
                import traceback
                traceback.print_exc()
                raise
            
            print("About to serialize task...")
            try:
                serializer = TaskSerializer(task)
                print("Task serialized successfully")
            except Exception as serialize_error:
                print("ERROR in task serialization:", str(serialize_error))
                import traceback
                traceback.print_exc()
                raise
            
            print("=== END DEBUG ===")
            return Response(serializer.data)
            
        except Exception as e:
            print("ERROR in update_progress:", str(e))
            import traceback
            traceback.print_exc()
            print("=== END DEBUG ===")
            raise
    
    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        """Add comment to task."""
        task = self.get_object()
        serializer = TaskCommentSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(task=task, author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def comments(self, request, pk=None):
        """Get task comments."""
        task = self.get_object()
        comments = task.comments.all()
        serializer = TaskCommentSerializer(comments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def progress_history(self, request, pk=None):
        """Get task progress history."""
        print("=== PROGRESS HISTORY DEBUG ===")
        print("Request user:", request.user)
        print("User ID:", getattr(request.user, 'id', 'No ID'))
        print("User is authenticated:", request.user.is_authenticated)
        print("Task ID:", pk)
        
        try:
            # Ensure user is authenticated
            if not request.user.is_authenticated:
                print("User not authenticated")
                return Response(
                    {"error": "Authentication required"},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            task = self.get_object()
            print("Task found:", task.id, task.title)
            print("Task assigned_to:", task.assigned_to.id if task.assigned_to else 'None')
            print("Task assigned_by:", task.assigned_by.id if task.assigned_by else 'None')
            
            history = task.progress_history.all()
            print("History count:", history.count())
            
            serializer = TaskProgressHistorySerializer(history, many=True)
            print("=== END DEBUG ===")
            return Response(serializer.data)
            
        except Exception as e:
            print("ERROR in progress_history:", str(e))
            import traceback
            traceback.print_exc()
            print("=== END DEBUG ===")
            raise
    
    @action(detail=True, methods=['get'])
    def process_steps(self, request, pk=None):
        """Get task process steps."""
        task = self.get_object()
        steps = task.process_steps.all()
        serializer = TaskProcessStepSerializer(steps, many=True)
        return Response(serializer.data)


class TaskProcessStepViewSet(viewsets.ModelViewSet):
    """Task process step views."""
    queryset = TaskProcessStep.objects.all()
    serializer_class = TaskProcessStepSerializer
    
    def get_queryset(self):
        """Filter steps based on user permissions."""
        user = self.request.user
        if user.is_superuser or user.is_admin:
            return TaskProcessStep.objects.all()
        elif user.is_supervisor:
            return TaskProcessStep.objects.filter(task__assigned_to__supervisor=user)
        else:
            return TaskProcessStep.objects.filter(task__assigned_to=user)
    
    def get_serializer_context(self):
        """Add task_id to serializer context for validation."""
        context = super().get_serializer_context()
        if self.action in ['create', 'update', 'partial_update']:
            task_id = self.request.data.get('task') or self.kwargs.get('pk')
            if task_id:
                context['task_id'] = task_id
        return context
    
    def create(self, request, *args, **kwargs):
        """Create a new process step with debugging."""
        print("=== PROCESS STEP CREATE DEBUG ===")
        print("Request data:", request.data)
        print("User:", request.user)
        print("Context:", self.get_serializer_context())
        print("=== END DEBUG ===")
        return super().create(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    def complete_step(self, request, pk=None):
        """Mark a process step as completed."""
        step = self.get_object()
        actual_hours = request.data.get('actual_hours')
        notes = request.data.get('notes', '')
        
        if not step.task.can_be_edited_by(request.user):
            return Response(
                {"error": "You don't have permission to complete this step"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        step.complete_step(actual_hours, notes)
        serializer = TaskProcessStepSerializer(step)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def reorder_steps(self, request):
        """Reorder process steps for a task."""
        task_id = request.data.get('task_id')
        step_orders = request.data.get('step_orders', [])
        
        if not task_id:
            return Response(
                {"error": "task_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return Response(
                {"error": "Task not found"},
                status=status.HTTP_404_NOT_FOUND
            )
            
        if not task.can_be_edited_by(request.user):
            return Response(
                {"error": "You don't have permission to reorder steps for this task"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update step orders
        for step_data in step_orders:
            step_id = step_data.get('id')
            new_order = step_data.get('order')
            if step_id and new_order is not None:
                TaskProcessStep.objects.filter(id=step_id).update(order=new_order)
        
        # Return updated steps
        steps = task.process_steps.all()
        serializer = TaskProcessStepSerializer(steps, many=True)
        return Response(serializer.data)


class TaskProgressHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Task progress history views."""
    queryset = TaskProgressHistory.objects.all()
    serializer_class = TaskProgressHistorySerializer
    
    def get_queryset(self):
        """Filter history based on user permissions."""
        user = self.request.user
        if user.is_superuser or user.is_admin:
            return TaskProgressHistory.objects.all()
        elif user.is_supervisor:
            return TaskProgressHistory.objects.filter(task__assigned_to__supervisor=user)
        else:
            return TaskProgressHistory.objects.filter(task__assigned_to=user)
    
    @action(detail=False, methods=['get'])
    def user_progress(self, request):
        """Get progress history for a specific user."""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {"error": "user_id parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check permissions
        if not (request.user.is_superuser or request.user.is_admin or 
                request.user.is_supervisor or request.user.id == int(user_id)):
            return Response(
                {"error": "You don't have permission to view this user's progress"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        history = TaskProgressHistory.objects.filter(user_id=user_id)
        serializer = TaskProgressHistorySerializer(history, many=True)
        return Response(serializer.data)


class TaskCommentViewSet(viewsets.ModelViewSet):
    """Task comment views."""
    queryset = TaskComment.objects.all()
    serializer_class = TaskCommentSerializer
    
    def get_queryset(self):
        """Filter comments based on user permissions."""
        user = self.request.user
        if user.is_superuser or user.is_admin:
            return TaskComment.objects.all()
        elif user.is_supervisor:
            return TaskComment.objects.filter(task__assigned_to__supervisor=user)
        else:
            return TaskComment.objects.filter(task__assigned_to=user)


class TaskNotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """Task notification views."""
    serializer_class = TaskNotificationSerializer
    
    def get_queryset(self):
        """Get notifications for current user."""
        return TaskNotification.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark notification as read."""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"message": "Notification marked as read"})
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Mark all notifications as read."""
        TaskNotification.objects.filter(user=request.user).update(is_read=True)
        return Response({"message": "All notifications marked as read"})


class AnalyticsViewSet(viewsets.ViewSet):
    """Analytics views."""
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get dashboard analytics."""
        user = request.user
        print(f"=== DASHBOARD DEBUG ===")
        print(f"User: {user.username} (ID: {user.id})")
        print(f"User role: {user.role}")
        print(f"User is_superuser: {user.is_superuser}")
        print(f"User is_admin: {user.is_admin}")
        print(f"User is_supervisor: {user.is_supervisor}")
        
        # Get tasks based on user permissions
        if user.is_superuser or user.is_admin:
            tasks = Task.objects.select_related('assigned_to', 'assigned_by').all()
            print(f"Admin/Superuser - All tasks: {tasks.count()}")
        elif user.is_supervisor:
            tasks = Task.objects.select_related('assigned_to', 'assigned_by').filter(assigned_to__supervisor=user)
            print(f"Supervisor - Tasks for interns: {tasks.count()}")
        else:
            tasks = Task.objects.select_related('assigned_to', 'assigned_by').filter(assigned_to=user)
            print(f"Intern - Tasks assigned to user: {tasks.count()}")
        
        # Filter out any tasks with invalid foreign key relationships
        valid_tasks = []
        for task in tasks:
            if task.assigned_to and task.assigned_by:
                valid_tasks.append(task)
            else:
                print(f"WARNING: Task {task.id} has invalid foreign key relationships")
        
        print(f"Valid tasks found: {len(valid_tasks)}")
        for task in valid_tasks:
            print(f"  - Task: {task.title} (Status: {task.status})")
            print(f"    Assigned to: {task.assigned_to} (Type: {type(task.assigned_to)})")
            print(f"    Assigned by: {task.assigned_by} (Type: {type(task.assigned_by)})")
            if hasattr(task.assigned_to, 'pk'):
                print(f"    Assigned to PK: {task.assigned_to.pk}")
            if hasattr(task.assigned_by, 'pk'):
                print(f"    Assigned by PK: {task.assigned_by.pk}")
        print(f"=== END DASHBOARD DEBUG ===")
        
        # Calculate statistics using the original QuerySet
        total_tasks = len(valid_tasks)
        completed_tasks = len([t for t in valid_tasks if t.status == Task.Status.COMPLETED])
        pending_tasks = len([t for t in valid_tasks if t.status == Task.Status.PENDING])
        overdue_tasks = len([
            t for t in valid_tasks 
            if t.due_date < timezone.now() and t.status in [Task.Status.PENDING, Task.Status.IN_PROGRESS]
        ])
        
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        # Tasks by status
        tasks_by_status = {}
        for task in valid_tasks:
            status = task.status
            tasks_by_status[status] = tasks_by_status.get(status, 0) + 1
        
        # Tasks by priority
        tasks_by_priority = {}
        for task in valid_tasks:
            priority = task.priority
            tasks_by_priority[priority] = tasks_by_priority.get(priority, 0) + 1
        
        # Recent tasks
        recent_tasks = sorted(valid_tasks, key=lambda x: x.created_at, reverse=True)[:5]
        recent_tasks_data = []
        for task in recent_tasks:
            try:
                recent_tasks_data.append({
                    'id': task.id,
                    'title': task.title,
                    'status': task.status,
                    'priority': task.priority,
                    'due_date': task.due_date,
                    'progress_percentage': task.progress_percentage,
                    'assigned_to_name': task.assigned_to.username if task.assigned_to else 'Unknown',
                    'assigned_by_name': task.assigned_by.username if task.assigned_by else 'Unknown'
                })
            except Exception as e:
                print(f"Error serializing recent task {task.id}: {e}")
                continue
        
        # Upcoming deadlines
        upcoming_deadlines = [
            t for t in valid_tasks 
            if t.due_date >= timezone.now() and 
               t.due_date <= timezone.now() + timedelta(days=7) and
               t.status in [Task.Status.PENDING, Task.Status.IN_PROGRESS]
        ]
        upcoming_deadlines = sorted(upcoming_deadlines, key=lambda x: x.due_date)[:5]
        upcoming_deadlines_data = []
        for task in upcoming_deadlines:
            try:
                upcoming_deadlines_data.append({
                    'id': task.id,
                    'title': task.title,
                    'status': task.status,
                    'priority': task.priority,
                    'due_date': task.due_date,
                    'progress_percentage': task.progress_percentage,
                    'assigned_to_name': task.assigned_to.username if task.assigned_to else 'Unknown',
                    'assigned_by_name': task.assigned_by.username if task.assigned_by else 'Unknown'
                })
            except Exception as e:
                print(f"Error serializing upcoming deadline task {task.id}: {e}")
                continue
        
        data = {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'pending_tasks': pending_tasks,
            'overdue_tasks': overdue_tasks,
            'completion_rate': round(completion_rate, 2),
            'tasks_by_status': tasks_by_status,
            'tasks_by_priority': tasks_by_priority,
            'recent_tasks': recent_tasks_data,
            'upcoming_deadlines': upcoming_deadlines_data,
        }
        
        serializer = AnalyticsSerializer(data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def user_stats(self, request):
        """Get user-specific statistics."""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {"error": "user_id parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        current_user = request.user
        if not (current_user.is_superuser or current_user.is_admin or 
                current_user.is_supervisor or current_user.id == int(user_id)):
            return Response(
                {"error": "You don't have permission to view this user's stats"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        tasks = Task.objects.filter(assigned_to=user)
        
        stats = {
            'total_tasks': tasks.count(),
            'completed_tasks': tasks.filter(status=Task.Status.COMPLETED).count(),
            'pending_tasks': tasks.filter(status=Task.Status.PENDING).count(),
            'overdue_tasks': tasks.filter(
                due_date__lt=timezone.now(),
                status__in=[Task.Status.PENDING, Task.Status.IN_PROGRESS]
            ).count(),
            'completion_rate': round(
                (tasks.filter(status=Task.Status.COMPLETED).count() / tasks.count() * 100)
                if tasks.count() > 0 else 0, 2
            ),
            'tasks_by_status': tasks.values('status').annotate(count=Count('id')),
            'tasks_by_priority': tasks.values('priority').annotate(count=Count('id')),
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def general_user_stats(self, request):
        """Get general user statistics for the Users page."""
        # Check permissions - only admin users can see general stats
        if not (request.user.is_superuser or request.user.is_admin):
            return Response(
                {"error": "You don't have permission to view general user statistics"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        queryset = User.objects.all()
        
        # Apply role-based filtering if user is not superuser
        if not request.user.is_superuser:
            queryset = queryset.exclude(role=User.Role.ADMIN)
        
        stats = {
            'total': queryset.count(),
            'active': queryset.filter(is_active=True).count(),
            'inactive': queryset.filter(is_active=False).count(),
            'by_role': {
                'admin': queryset.filter(role=User.Role.ADMIN).count(),
                'supervisor': queryset.filter(role=User.Role.SUPERVISOR).count(),
                'intern': queryset.filter(role=User.Role.INTERN).count(),
            },
            'by_department': queryset.values('department').annotate(
                count=Count('id')
            ).order_by('-count')
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def test_ai(self, request):
        """Test endpoint to verify routing."""
        print("=== TEST AI ENDPOINT CALLED ===")
        return Response({'message': 'Test AI endpoint working!'})
    
    @action(detail=False, methods=['get'])
    def ai_analytics(self, request):
        """
        AI-powered analytics endpoint using LangGraph workflow
        Provides intelligent insights about task performance, user efficiency, and recommendations.
        
        Role-based access:
        - Interns: See only their own performance metrics
        - Supervisors: See their team's performance + system health
        - Admins: See everything (full system analytics)
        """
        print("=== AI ANALYTICS ENDPOINT CALLED ===")
        print(f"Request method: {request.method}")
        print(f"Request path: {request.path}")
        print(f"Request user: {request.user}")
        print(f"User authenticated: {request.user.is_authenticated}")
        print(f"User role: {getattr(request.user, 'role', 'Unknown')}")
        print("=== END REQUEST DEBUG ===")
        
        try:
            print("=== STARTING LANGGRAPH AI ANALYTICS ===")
            
            # Run the LangGraph AI analytics workflow
            ai_result = run_ai_analytics()
            
            if not ai_result:
                print("ERROR: AI workflow failed")
                return Response(
                    {'error': 'AI workflow execution failed'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            print("=== LANGGRAPH WORKFLOW COMPLETED SUCCESSFULLY ===")
            print(f"Workflow steps completed: {ai_result.get('workflow_step', 'unknown')}")
            
            # Extract data from AI workflow result
            system_health = ai_result.get('system_health', {})
            user_metrics = ai_result.get('user_metrics', {})
            priority_analysis = ai_result.get('priority_analysis', {})
            recommendations = ai_result.get('recommendations', [])
            ai_insights = ai_result.get('ai_insights', '')
            
            # Apply role-based filtering
            user = request.user
            filtered_analytics = {}
            
            if user.is_superuser or getattr(user, 'role', None) == User.Role.ADMIN:
                # Admins see everything
                print("=== ADMIN ACCESS: Full analytics ===")
                filtered_analytics = {
                    'summary': {
                        'total_tasks': system_health.get('total_tasks', 0),
                        'completed_tasks': system_health.get('completed_tasks', 0),
                        'overdue_tasks': system_health.get('overdue_tasks', 0),
                        'active_tasks': system_health.get('active_tasks', 0)
                    },
                    'user_performance': list(user_metrics.values()),
                    'system_health': system_health,
                    'priority_analysis': priority_analysis,
                    'recommendations': recommendations,
                    'ai_insights': ai_insights,
                    'workflow_status': ai_result.get('workflow_step', 'completed'),
                    'generated_at': timezone.now().isoformat(),
                    'ai_technology': 'LangGraph Workflow',
                    'access_level': 'admin_full'
                }
                
            elif getattr(user, 'role', None) == User.Role.SUPERVISOR:
                # Supervisors see their team's performance + system health
                print("=== SUPERVISOR ACCESS: Team + System analytics ===")
                
                # Filter user metrics to only show interns supervised by this supervisor
                team_user_metrics = {}
                for user_id, user_data in user_metrics.items():
                    if user_data.get('user', {}).get('role') == User.Role.INTERN:
                        # Check if this intern is supervised by current supervisor
                        try:
                            intern_user = User.objects.get(id=user_id)
                            if hasattr(intern_user, 'supervisor') and intern_user.supervisor == user:
                                team_user_metrics[user_id] = user_data
                        except User.DoesNotExist:
                            continue
                
                filtered_analytics = {
                    'summary': {
                        'total_tasks': system_health.get('total_tasks', 0),
                        'completed_tasks': system_health.get('completed_tasks', 0),
                        'overdue_tasks': system_health.get('overdue_tasks', 0),
                        'active_tasks': system_health.get('active_tasks', 0)
                    },
                    'user_performance': list(team_user_metrics.values()),
                    'system_health': system_health,
                    'priority_analysis': priority_analysis,
                    'recommendations': recommendations,
                    'ai_insights': ai_insights,
                    'workflow_status': ai_result.get('workflow_step', 'completed'),
                    'generated_at': timezone.now().isoformat(),
                    'ai_technology': 'LangGraph Workflow',
                    'access_level': 'supervisor_team'
                }
                
            else:
                # Interns see only their own performance
                print("=== INTERN ACCESS: Personal analytics only ===")
                print(f"Current user ID: {user.id}")
                print(f"User metrics keys: {list(user_metrics.keys())}")
                print(f"Looking for user ID: {user.id} in user_metrics")
                
                # Filter user metrics to only show current user
                personal_metrics = {}
                current_user_id = user.id  # Use integer, not string
                if current_user_id in user_metrics:
                    personal_metrics[current_user_id] = user_metrics[current_user_id]
                    print(f"Found personal metrics: {personal_metrics[current_user_id]}")
                else:
                    print(f"WARNING: User {current_user_id} not found in user_metrics!")
                    print(f"Available user IDs: {list(user_metrics.keys())}")
                    # Create default metrics for this user if not found
                    personal_metrics[current_user_id] = {
                        'user': {
                            'id': user.id,
                            'name': f"{user.first_name} {user.last_name}",
                            'role': user.role
                        },
                        'total_assigned': 0,
                        'completed': 0,
                        'overdue': 0,
                        'in_progress': 0,
                        'pending': 0,
                        'completion_rate': 0,
                        'performance_score': 0
                    }
                    print(f"Created default metrics for user {current_user_id}")
                
                # For interns, provide limited system health (just their task context)
                personal_system_health = {
                    'total_tasks': system_health.get('total_tasks', 0),
                    'personal_tasks': personal_metrics.get(current_user_id, {}).get('total_assigned', 0),
                    'personal_completed': personal_metrics.get(current_user_id, {}).get('completed', 0),
                    'personal_overdue': personal_metrics.get(current_user_id, {}).get('overdue', 0),
                    'personal_in_progress': personal_metrics.get(current_user_id, {}).get('in_progress', 0)
                }
                
                # Filter recommendations to only show relevant ones for interns
                print(f"=== FILTERING RECOMMENDATIONS FOR INTERN {current_user_id} ===")
                print(f"Total recommendations available: {len(recommendations)}")
                print(f"Current user ID: {current_user_id}")
                
                filtered_recommendations = []
                for rec in recommendations:
                    print(f"Checking recommendation: {rec.get('message', 'No message')} for user {rec.get('user_id', 'No ID')}")
                    # Interns only see recommendations about themselves
                    if rec.get('user_id') == current_user_id:
                        filtered_recommendations.append(rec)
                        print(f"  -> Added to filtered recommendations")
                    else:
                        print(f"  -> Filtered out (different user)")
                
                print(f"Final filtered recommendations: {len(filtered_recommendations)}")
                
                filtered_analytics = {
                    'summary': {
                        'total_tasks': system_health.get('total_tasks', 0),
                        'personal_tasks': personal_metrics.get(current_user_id, {}).get('total_assigned', 0),
                        'personal_completed': personal_metrics.get(current_user_id, {}).get('completed', 0),
                        'personal_overdue': personal_metrics.get(current_user_id, {}).get('overdue', 0)
                    },
                    'user_performance': list(personal_metrics.values()),
                    'system_health': personal_system_health,
                    'priority_analysis': {},  # No priority analysis for interns
                    'recommendations': filtered_recommendations,  # Only personal recommendations
                    'ai_insights': ai_insights,  # Keep insights for motivation
                    'workflow_status': ai_result.get('workflow_step', 'completed'),
                    'generated_at': timezone.now().isoformat(),
                    'ai_technology': 'LangGraph Workflow',
                    'access_level': 'intern_personal'
                }
            
            print(f"AI Analytics filtered successfully for {user.username} (Role: {getattr(user, 'role', 'Unknown')}):")
            print(f"- Access Level: {filtered_analytics.get('access_level', 'unknown')}")
            print(f"- User Performance: {len(filtered_analytics.get('user_performance', []))} users")
            print(f"- System Health: {len(filtered_analytics.get('system_health', {}))} metrics")
            
            return Response(filtered_analytics)
            
        except Exception as e:
            print(f"ERROR in AI analytics: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response(
                {'error': f'AI analytics failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )