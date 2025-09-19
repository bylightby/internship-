from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model with role-based authentication.
    """
    class Role(models.TextChoices):
        ADMIN = 'admin', _('Administrator')
        SUPERVISOR = 'supervisor', _('Supervisor')
        INTERN = 'intern', _('Intern')

    # Additional fields
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.INTERN,
        verbose_name=_('Role')
    )
    
    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name=_('Phone Number')
    )
    
    department = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name=_('Department')
    )
    
    student_id = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name=_('Student ID')
    )
    
    supervisor = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='interns',
        verbose_name=_('Supervisor')
    )
    
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        verbose_name=_('Profile Picture')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Active')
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
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_supervisor(self):
        return self.role == self.Role.SUPERVISOR

    @property
    def is_intern(self):
        return self.role == self.Role.INTERN

    def can_manage_users(self):
        """Check if user can manage other users."""
        return self.is_admin or self.is_supervisor

    def can_assign_tasks(self):
        """Check if user can assign tasks."""
        return self.is_admin or self.is_supervisor

    def can_view_all_tasks(self):
        """Check if user can view all tasks."""
        return self.is_admin or self.is_supervisor

    def get_managed_interns(self):
        """Get interns managed by this user."""
        if self.is_admin:
            return User.objects.filter(role=self.Role.INTERN)
        elif self.is_supervisor:
            return self.interns.all()
        return User.objects.none() 