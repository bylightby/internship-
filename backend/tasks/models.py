from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from users.models import User


class Task(models.Model):
    """
    Task model for managing intern assignments and progress tracking.
    """
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')
        ON_HOLD = 'on_hold', _('On Hold')

    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        URGENT = 'urgent', _('Urgent')

    # Basic task information
    title = models.CharField(
        max_length=200,
        verbose_name=_('Title')
    )
    
    description = models.TextField(
        verbose_name=_('Description')
    )
    
    # Assignment and ownership
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_tasks',
        verbose_name=_('Assigned By')
    )
    
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_tasks_to',
        verbose_name=_('Assigned To')
    )
    
    # Dates and deadlines
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    assigned_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Assigned Date')
    )
    
    due_date = models.DateTimeField(
        verbose_name=_('Due Date')
    )
    
    completed_date = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Completed Date')
    )
    
    # Status and priority
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_('Status')
    )
    
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        verbose_name=_('Priority')
    )
    
    # Progress tracking
    progress_percentage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name=_('Progress Percentage')
    )
    
    # Additional fields
    estimated_hours = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Estimated Hours')
    )
    
    actual_hours = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Actual Hours')
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Notes')
    )
    
    attachments = models.FileField(
        upload_to='task_attachments/',
        blank=True,
        null=True,
        verbose_name=_('Attachments')
    )

    class Meta:
        verbose_name = _('Task')
        verbose_name_plural = _('Tasks')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.assigned_to.get_full_name()}"

    @property
    def is_overdue(self):
        """Check if task is overdue."""
        from django.utils import timezone
        return self.due_date < timezone.now() and self.status != self.Status.COMPLETED

    @property
    def is_completed(self):
        """Check if task is completed."""
        return self.status == self.Status.COMPLETED

    @property
    def days_remaining(self):
        """Calculate days remaining until due date."""
        from django.utils import timezone
        if self.is_completed:
            return 0
        delta = self.due_date - timezone.now()
        return max(0, delta.days)

    def update_progress(self, percentage, notes=None, user=None):
        """Update task progress and status."""
        old_progress = self.progress_percentage
        self.progress_percentage = max(0, min(100, percentage))
        
        if self.progress_percentage == 100:
            self.status = self.Status.COMPLETED
            from django.utils import timezone
            self.completed_date = timezone.now()
        elif self.progress_percentage > 0:
            self.status = self.Status.IN_PROGRESS
        
        self.save()
        
        # Create progress history entry
        if user:
            # Use custom notes if provided, otherwise use a descriptive fallback
            if notes and notes.strip():
                history_notes = notes
            else:
                history_notes = f"Progress updated from {old_progress}% to {self.progress_percentage}%"
            
            TaskProgressHistory.objects.create(
                task=self,
                user=user,
                old_progress=old_progress,
                new_progress=self.progress_percentage,
                notes=history_notes
            )

    def can_be_edited_by(self, user):
        """Check if user can edit this task."""
        return (user == self.assigned_by or 
                user == self.assigned_to or 
                user.is_admin or 
                user.is_supervisor)

    def can_be_deleted_by(self, user):
        """Check if user can delete this task."""
        return (user == self.assigned_by or 
                user.is_admin or 
                user.is_supervisor)


class TaskProcessStep(models.Model):
    """
    Individual steps within a task that interns can organize and track.
    """
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='process_steps',
        verbose_name=_('Task')
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('Step Title')
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Step Description')
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Order')
    )
    
    is_completed = models.BooleanField(
        default=False,
        verbose_name=_('Is Completed')
    )
    
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Completed At')
    )
    
    estimated_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Estimated Hours')
    )
    
    actual_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Actual Hours')
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Notes')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Updated At')
    )

    class Meta:
        verbose_name = _('Task Process Step')
        verbose_name_plural = _('Task Process Steps')
        ordering = ['order', 'created_at']
        unique_together = ['task', 'order']

    def __str__(self):
        return f"{self.task.title} - Step {self.order}: {self.title}"

    def complete_step(self, actual_hours=None, notes=None):
        """Mark step as completed."""
        self.is_completed = True
        from django.utils import timezone
        self.completed_at = timezone.now()
        if actual_hours is not None:
            self.actual_hours = actual_hours
        if notes:
            self.notes = notes
        self.save()


class TaskProgressHistory(models.Model):
    """
    Track all progress updates for audit and admin visibility.
    """
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='progress_history',
        verbose_name=_('Task')
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='task_progress_updates',
        verbose_name=_('User')
    )
    
    old_progress = models.IntegerField(
        verbose_name=_('Old Progress')
    )
    
    new_progress = models.IntegerField(
        verbose_name=_('New Progress')
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Notes')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )

    class Meta:
        verbose_name = _('Task Progress History')
        verbose_name_plural = _('Task Progress History')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.task.title} - {self.old_progress}% → {self.new_progress}% by {self.user.get_full_name()}"


class TaskComment(models.Model):
    """
    Comments on tasks for communication between users.
    """
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name=_('Task')
    )
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='task_comments',
        verbose_name=_('Author')
    )
    
    content = models.TextField(
        verbose_name=_('Content')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Updated At')
    )

    class Meta:
        verbose_name = _('Task Comment')
        verbose_name_plural = _('Task Comments')
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment by {self.author.get_full_name()} on {self.task.title}"


class TaskNotification(models.Model):
    """
    Notifications for task-related events.
    """
    class NotificationType(models.TextChoices):
        TASK_ASSIGNED = 'task_assigned', _('Task Assigned')
        TASK_COMPLETED = 'task_completed', _('Task Completed')
        TASK_OVERDUE = 'task_overdue', _('Task Overdue')
        TASK_UPDATED = 'task_updated', _('Task Updated')
        COMMENT_ADDED = 'comment_added', _('Comment Added')
        PROGRESS_UPDATED = 'progress_updated', _('Progress Updated')
        STEP_COMPLETED = 'step_completed', _('Step Completed')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('User')
    )
    
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('Task')
    )
    
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
        verbose_name=_('Notification Type')
    )
    
    message = models.TextField(
        verbose_name=_('Message')
    )
    
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('Is Read')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created At')
    )

    class Meta:
        verbose_name = _('Task Notification')
        verbose_name_plural = _('Task Notifications')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification_type} - {self.user.get_full_name()}" 