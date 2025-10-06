"""
URLs para la aplicación de cuentas
"""

from django.urls import path, include
from . import views

app_name = 'accounts'

urlpatterns = [
    # Vistas web
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('auth/error/', views.auth_error_view, name='auth_error'),
    
    # API endpoints
    path('api/user/profile/', views.UserProfileView.as_view(), name='user_profile'),
    path('api/users/', views.UserListView.as_view(), name='user_list'),
    path('api/user/info/', views.user_info, name='user_info'),
    path('api/auth/google/login/', views.google_login, name='google_login'),
]