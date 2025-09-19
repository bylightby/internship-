from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Q
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Enhanced admin interface for User model."""
    
    list_display = (
        'username', 'email', 'full_name', 'role', 'department', 
        'supervisor_info', 'is_active', 'created_at', 'task_count'
    )
    list_filter = (
        'role', 'department', 'is_active', 'created_at', 
        'last_login', 'is_staff', 'is_superuser'
    )
    search_fields = (
        'username', 'email', 'first_name', 'last_name', 
        'student_id', 'phone', 'department'
    )
    ordering = ('-created_at',)
    list_per_page = 25
    
    # Enhanced list display with custom methods
    def full_name(self, obj):
        """Display full name with styling."""
        if obj.first_name and obj.last_name:
            return format_html(
                '<strong>{}</strong> {}', 
                obj.first_name, 
                obj.last_name
            )
        return obj.username
    full_name.short_description = 'Full Name'
    full_name.admin_order_field = 'first_name'
    
    def supervisor_info(self, obj):
        """Display supervisor information."""
        if obj.supervisor:
            url = reverse('admin:users_user_change', args=[obj.supervisor.id])
            return format_html(
                '<a href="{}">{}</a>', 
                url, 
                obj.supervisor.get_full_name() or obj.supervisor.username
            )
        return '-'
    supervisor_info.short_description = 'Supervisor'
    
    def task_count(self, obj):
        """Display task count with link."""
        count = obj.assigned_tasks.count()
        if count > 0:
            url = f"{reverse('admin:tasks_task_changelist')}?assigned_to__id__exact={obj.id}"
            return format_html(
                '<a href="{}" class="badge badge-info">{}</a>', 
                url, 
                count
            )
        return '0'
    task_count.short_description = 'Tasks'
    
    # Enhanced fieldsets
    fieldsets = (
        (None, {
            'fields': ('username', 'password'),
            'classes': ('wide',)
        }),
        (_('Personal Information'), {
            'fields': (
                'first_name', 'last_name', 'email', 'phone', 
                'profile_picture', 'student_id'
            ),
            'classes': ('wide',)
        }),
        (_('Role & Department'), {
            'fields': ('role', 'department', 'supervisor'),
            'classes': ('wide',)
        }),
        (_('Account Status'), {
            'fields': ('is_active', 'is_staff', 'is_superuser'),
            'classes': ('wide',)
        }),
        (_('Permissions'), {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        (_('Important Dates'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'password1', 'password2',
                'first_name', 'last_name', 'role', 'department'
            ),
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')
    
    # Bulk actions
    actions = ['activate_users', 'deactivate_users', 'assign_supervisor', 'export_users']
    
    def activate_users(self, request, queryset):
        """Activate selected users."""
        updated = queryset.update(is_active=True)
        self.message_user(
            request, 
            f'Successfully activated {updated} user(s).'
        )
    activate_users.short_description = "Activate selected users"
    
    def deactivate_users(self, request, queryset):
        """Deactivate selected users."""
        updated = queryset.update(is_active=False)
        self.message_user(
            request, 
            f'Successfully deactivated {updated} user(s).'
        )
    deactivate_users.short_description = "Deactivate selected users"
    
    def assign_supervisor(self, request, queryset):
        """Assign supervisor to selected users."""
        # This would typically open a form to select supervisor
        self.message_user(
            request, 
            f'Supervisor assignment for {queryset.count()} user(s) - implement form logic'
        )
    assign_supervisor.short_description = "Assign supervisor to selected users"
    
    def export_users(self, request, queryset):
        """Export selected users data."""
        # This would implement CSV/Excel export
        self.message_user(
            request, 
            f'Export functionality for {queryset.count()} user(s) - implement export logic'
        )
    export_users.short_description = "Export selected users"
    
    def get_queryset(self, request):
        """Enhanced queryset with annotations."""
        qs = super().get_queryset(request)
        qs = qs.select_related('supervisor').annotate(
            task_count=Count('assigned_tasks', distinct=True)
        )
        
        # Filter based on admin permissions
        if request.user.is_superuser:
            return qs
        elif request.user.is_admin:
            return qs.exclude(role=User.Role.ADMIN)
        elif request.user.is_supervisor:
            return qs.filter(supervisor=request.user)
        return qs.none()
    
    def get_search_results(self, request, queryset, search_term):
        """Enhanced search functionality."""
        if search_term:
            queryset = queryset.filter(
                Q(username__icontains=search_term) |
                Q(email__icontains=search_term) |
                Q(first_name__icontains=search_term) |
                Q(last_name__icontains=search_term) |
                Q(student_id__icontains=search_term) |
                Q(department__icontains=search_term)
            )
        return queryset, True
    
    def get_list_display(self, request):
        """Dynamic list display based on user permissions."""
        list_display = list(super().get_list_display(request))
        
        # Add supervisor column for admin users
        if request.user.is_superuser or request.user.is_admin:
            if 'supervisor_info' not in list_display:
                list_display.insert(list_display.index('department') + 1, 'supervisor_info')
        
        return list_display


# Register additional admin models if needed
admin.site.site_header = "Intern Tracker Administration"
admin.site.site_title = "Intern Tracker Admin"
admin.site.index_title = "Welcome to Intern Tracker Administration" 