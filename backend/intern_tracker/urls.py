"""
URL configuration for intern_tracker project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from api.views import (
    AuthViewSet, UserViewSet, TaskViewSet, TaskCommentViewSet,
    TaskNotificationViewSet, AnalyticsViewSet, TaskProcessStepViewSet,
    TaskProgressHistoryViewSet
)

# Create router and register viewsets
router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='users')
router.register(r'tasks', TaskViewSet, basename='tasks')
router.register(r'comments', TaskCommentViewSet, basename='comments')
router.register(r'notifications', TaskNotificationViewSet, basename='notifications')
router.register(r'process-steps', TaskProcessStepViewSet, basename='process-steps')
router.register(r'progress-history', TaskProgressHistoryViewSet, basename='progress-history')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(router.urls)),
    path('token/refresh/', AuthViewSet.as_view({'post': 'refresh'}), name='token_refresh'),
    path('analytics/dashboard/', AnalyticsViewSet.as_view({'get': 'dashboard'}), name='dashboard'),
    path('analytics/user-stats/', AnalyticsViewSet.as_view({'get': 'user_stats'}), name='user-stats'),
    path('analytics/general-user-stats/', AnalyticsViewSet.as_view({'get': 'general_user_stats'}), name='general-user-stats'),
    path('test_ai/', AnalyticsViewSet.as_view({'get': 'test_ai'}), name='test_ai'),
    path('ai_analytics/', AnalyticsViewSet.as_view({'get': 'ai_analytics'}), name='ai_analytics'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) 