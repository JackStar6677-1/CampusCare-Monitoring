"""
Vistas para la aplicación de cuentas
"""

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from social_django.utils import psa
from .models import User
from .serializers import UserSerializer, UserProfileSerializer


@login_required
def dashboard_view(request):
    """
    Vista principal del dashboard
    """
    return render(request, 'dashboard.html', {
        'user': request.user
    })


def login_view(request):
    """
    Vista de login
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'login.html')


def auth_error_view(request):
    """
    Vista de error de autenticación
    """
    messages.error(request, 'Error en la autenticación. Inténtalo nuevamente.')
    return redirect('login')


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Vista para obtener y actualizar el perfil del usuario
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class UserListView(generics.ListAPIView):
    """
    Vista para listar usuarios (solo administradores)
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_admin():
            return User.objects.all()
        return User.objects.none()


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def google_login(request):
    """
    Endpoint para login con Google OAuth 2.0
    """
    try:
        # Esta vista se maneja principalmente por social-auth
        return Response({
            'message': 'Redirigir a Google OAuth',
            'redirect_url': '/auth/login/google-oauth2/'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Error en el login con Google',
            'detail': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_info(request):
    """
    Endpoint para obtener información del usuario autenticado
    """
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


