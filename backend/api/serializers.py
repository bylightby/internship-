from rest_framework import serializers
from django.contrib.auth import authenticate
from users.models import User
from tasks.models import Task, TaskComment, TaskNotification, TaskProcessStep, TaskProgressHistory


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role', 
                 'phone', 'department', 'student_id', 'supervisor', 'profile_picture', 
                 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users."""
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm', 'first_name', 
                 'last_name', 'role', 'phone', 'department', 'student_id')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating existing users."""
    password = serializers.CharField(write_only=True, required=False)
    password_confirm = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 
                 'phone', 'department', 'student_id', 'supervisor', 'is_active')
    
    def validate(self, attrs):
        # Only validate password if it's provided
        if 'password' in attrs and attrs['password']:
            if 'password_confirm' not in attrs or attrs['password'] != attrs['password_confirm']:
                raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def update(self, instance, validated_data):
        # Handle password update if provided
        if 'password' in validated_data and validated_data['password']:
            password = validated_data.pop('password')
            validated_data.pop('password_confirm', None)
            instance.set_password(password)
        
        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class LoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include username and password')
        
        return attrs


class TaskProcessStepSerializer(serializers.ModelSerializer):
    """Serializer for TaskProcessStep model."""
    
    class Meta:
        model = TaskProcessStep
        fields = ('id', 'task', 'title', 'description', 'order', 'is_completed', 
                 'completed_at', 'estimated_hours', 'actual_hours', 'notes', 
                 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate_order(self, value):
        """Ensure order is unique within the task."""
        task_id = self.context.get('task_id') or self.instance.task.id if self.instance else None
        if task_id:
            existing = TaskProcessStep.objects.filter(task_id=task_id, order=value)
            if self.instance:
                existing = existing.exclude(id=self.instance.id)
            if existing.exists():
                raise serializers.ValidationError("Order must be unique within the task")
        return value


class TaskProgressHistorySerializer(serializers.ModelSerializer):
    """Serializer for TaskProgressHistory model."""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = TaskProgressHistory
        fields = ('id', 'task', 'user', 'old_progress', 'new_progress', 
                 'notes', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task model."""
    assigned_by = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    assigned_by_id = serializers.IntegerField(write_only=True)
    assigned_to_id = serializers.IntegerField(write_only=True)
    process_steps = TaskProcessStepSerializer(many=True, read_only=True)
    progress_history = TaskProgressHistorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'assigned_by', 'assigned_to', 
                 'assigned_by_id', 'assigned_to_id', 'created_at', 'assigned_date', 
                 'due_date', 'completed_date', 'status', 'priority', 
                 'progress_percentage', 'estimated_hours', 'actual_hours', 
                 'notes', 'attachments', 'process_steps', 'progress_history')
        read_only_fields = ('id', 'created_at', 'assigned_date')
    
    def validate_due_date(self, value):
        """Validate that due date is in the future."""
        from django.utils import timezone
        if value <= timezone.now():
            raise serializers.ValidationError("Due date must be in the future")
        return value
    
    def validate_progress_percentage(self, value):
        """Validate progress percentage is between 0 and 100."""
        if value < 0 or value > 100:
            raise serializers.ValidationError("Progress percentage must be between 0 and 100")
        return value


class TaskCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new tasks."""
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        source='assigned_to'
    )
    
    class Meta:
        model = Task
        fields = ('title', 'description', 'assigned_to_id', 'due_date', 'priority', 
                 'status', 'estimated_hours', 'progress_percentage', 'notes')
    
    def create(self, validated_data):
        print("=== SERIALIZER CREATE DEBUG ===")
        print("Validated data received:", validated_data)
        validated_data['assigned_by'] = self.context['request'].user
        print("After adding assigned_by:", validated_data)
        result = super().create(validated_data)
        print("Task created in serializer:", result.id)
        print("=== END SERIALIZER DEBUG ===")
        return result


class TaskUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating tasks."""
    
    class Meta:
        model = Task
        fields = ('title', 'description', 'status', 'priority', 'progress_percentage', 
                 'estimated_hours', 'actual_hours', 'notes', 'attachments')
    
    def validate(self, attrs):
        task = self.instance
        user = self.context['request'].user
        
        # Check if user can edit this task
        if not task.can_be_edited_by(user):
            raise serializers.ValidationError("You don't have permission to edit this task")
        
        return attrs


class TaskCommentSerializer(serializers.ModelSerializer):
    """Serializer for TaskComment model."""
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = TaskComment
        fields = ('id', 'task', 'author', 'content', 'created_at', 'updated_at')
        read_only_fields = ('id', 'author', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


class TaskNotificationSerializer(serializers.ModelSerializer):
    """Task notification views."""
    task = TaskSerializer(read_only=True)
    
    class Meta:
        model = TaskNotification
        fields = ('id', 'user', 'task', 'notification_type', 'message', 'is_read', 'created_at')
        read_only_fields = ('id', 'user', 'task', 'notification_type', 'message', 'created_at')


class AnalyticsSerializer(serializers.Serializer):
    """Serializer for analytics data."""
    total_tasks = serializers.IntegerField()
    completed_tasks = serializers.IntegerField()
    pending_tasks = serializers.IntegerField()
    overdue_tasks = serializers.IntegerField()
    completion_rate = serializers.FloatField()
    tasks_by_status = serializers.DictField()
    tasks_by_priority = serializers.DictField()
    recent_tasks = serializers.ListField(child=serializers.DictField())
    upcoming_deadlines = serializers.ListField(child=serializers.DictField())
    
    def validate(self, data):
        print("=== ANALYTICS VALIDATION DEBUG ===")
        print("Data received:", data)
        print("Data type:", type(data))
        print("=== END VALIDATION DEBUG ===")
        return data 