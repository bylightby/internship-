from django.contrib import admin
from .models import Task, TaskComment, TaskNotification


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Admin interface for Task model."""
    
    list_display = ('title', 'assigned_to', 'assigned_by', 'status', 'priority', 'due_date', 'progress_percentage', 'is_overdue')
    list_filter = ('status', 'priority', 'assigned_by', 'assigned_to', 'created_at', 'due_date')
    search_fields = ('title', 'description', 'assigned_to__username', 'assigned_to__first_name', 'assigned_to__last_name')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'priority')
        }),
        ('Assignment', {
            'fields': ('assigned_by', 'assigned_to')
        }),
        ('Dates', {
            'fields': ('due_date', 'completed_date')
        }),
        ('Progress', {
            'fields': ('status', 'progress_percentage', 'estimated_hours', 'actual_hours')
        }),
        ('Additional', {
            'fields': ('notes', 'attachments')
        }),
    )
    
    readonly_fields = ('created_at', 'assigned_date')
    
    def get_queryset(self, request):
        """Filter tasks based on user permissions."""
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        elif request.user.is_admin:
            return qs
        elif request.user.is_supervisor:
            return qs.filter(assigned_to__supervisor=request.user)
        else:
            return qs.filter(assigned_to=request.user)


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    """Admin interface for TaskComment model."""
    
    list_display = ('task', 'author', 'created_at', 'updated_at')
    list_filter = ('created_at', 'author')
    search_fields = ('content', 'task__title', 'author__username')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Comment Information', {
            'fields': ('task', 'author', 'content')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')


@admin.register(TaskNotification)
class TaskNotificationAdmin(admin.ModelAdmin):
    """Admin interface for TaskNotification model."""
    
    list_display = ('user', 'task', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'task__title', 'message')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Notification Information', {
            'fields': ('user', 'task', 'notification_type', 'message')
        }),
        ('Status', {
            'fields': ('is_read',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at',)
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        """Mark selected notifications as read."""
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} notifications marked as read.')
    mark_as_read.short_description = "Mark selected notifications as read"
    
    def mark_as_unread(self, request, queryset):
        """Mark selected notifications as unread."""
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} notifications marked as unread.')
    mark_as_unread.short_description = "Mark selected notifications as unread" 